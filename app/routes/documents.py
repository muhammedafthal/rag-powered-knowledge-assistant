from fastapi import APIRouter, UploadFile, File, HTTPException
import uuid
from pathlib import Path
import shutil
import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client.models import PointStruct
import hashlib

from app.services.embedding import generate_embedding
from app.services.vector_store import store_points, search_points, document_exists, delete_document_points, get_all_documents
from app.services.generation import generate_answer
from app.schemas.documents import DocumentResponse, UploadDocumentResponse, SearchRequest, SearchResponse, AskResponse, DeleteDocumentResponse


router = APIRouter()

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

project_root = Path(__file__).parent.parent.parent
documents_dir = project_root.joinpath("documents")
documents_dir.mkdir(exist_ok=True, parents=True)

@router.post("/upload", status_code=201, response_model=UploadDocumentResponse)
def read_file(file: UploadFile = File()):
    if file.filename.lower().endswith(".pdf"):
        read_file_byte = file.file.read()
        file_hash = hashlib.sha256(read_file_byte).hexdigest()
        file.file.seek(0)
        if document_exists(file_hash):
            raise HTTPException(
                status_code=409,
                detail= "This document has already been uploaded."
            )
        new_id = uuid.uuid4()
        str_id = str(new_id)
        new_file = str_id + ".pdf"
        file_path = documents_dir.joinpath(new_file)
        with file_path.open("wb") as opened_file:
            shutil.copyfileobj(file.file, opened_file)

        try:
            doc = pymupdf.open(file_path)
            extracted_text = []
            for index, page in enumerate(doc):
                page_number = index + 1
                text = page.get_text()
                extracted_text.append({"page_number": page_number, "text": text})

            counts = doc.page_count
            doc.close()
            if not any(page["text"].strip() for page in extracted_text):
                file_path.unlink()
                raise HTTPException(
                    status_code=400,
                    detail="No extractable text found in the PDF."
                )
            chunks = []
            chunk_index = 0
            chunk_embeddings = []
            for et in extracted_text:
                page_number = et["page_number"]
                text = et["text"]
                page_chunks = text_splitter.split_text(text)
                for pc in page_chunks:
                    chunks.append({
                        "document_id": str_id,
                        "file_hash": file_hash,
                        "file_name": file.filename,
                        "page_number": page_number,
                        "chunk_index": chunk_index,
                        "text": pc
                    })
                    chunk_index += 1
                    generated_embedding = generate_embedding(pc)
                    chunk_embeddings.append(generated_embedding.tolist())
            points = []
            for chunk, embedding in zip(chunks, chunk_embeddings):
                point = PointStruct(
                    id=uuid.uuid4(),
                    vector=embedding,
                    payload=chunk
                )
                points.append(point)
            store_points(points)
        except Exception:
            delete_document_points(str_id)
            if file_path.exists():
                file_path.unlink()
            raise

        return {
                "file_name": file.filename,
                "document_id": str_id,
                "page_count": counts,
                "chunk_count": len(chunks),
                "status": "uploaded"
            }
    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file!"
        )


@router.post("/search", status_code=200, response_model=SearchResponse)
def search_documents(request: SearchRequest):
    generated_embedding = generate_embedding(request.question)
    query_vector = generated_embedding.tolist()
    results = search_points(query_vector)
    search_results = [
        {
            "text": result.payload["text"],
            "file_name": result.payload["file_name"],
            "score": result.score,
            "page_number": result.payload["page_number"],
            "chunk_index": result.payload["chunk_index"]
        }
        for result in results
    ]
    return {
        "question": request.question,
        "results": search_results
    }


@router.post("/ask", status_code=200, response_model=AskResponse)
def ask_documents(request: SearchRequest):
    generated_embedding = generate_embedding(request.question)
    query_vector = generated_embedding.tolist()
    results = search_points(query_vector)
    if not results:
        return {
            "requested_question": request.question,
            "generated_answer": "I couldn't find relevant information in the uploaded documents to answer your question.",
            "sources": []
        }
    context = "\n".join(
        result.payload["text"] for result in results
    )
    answer = generate_answer(request.question, context)
    sources = [
        {
            "file_name": result.payload["file_name"],
            "page_number": result.payload["page_number"],
            "chunk_index": result.payload["chunk_index"]
        }
        for result in results
    ]

    return {
        "requested_question": request.question,
        "generated_answer": answer["generated_text"],
        "sources": sources
    }


@router.get("/", status_code=200, response_model=list[DocumentResponse])
def list_documents():
    documents = get_all_documents()
    return documents


@router.delete("/{document_id}", status_code=200, response_model=DeleteDocumentResponse)
def delete_document(document_id: str):
    document = get_all_documents()
    if not any(page["document_id"] == document_id for page in document):
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = documents_dir.joinpath(document_id + ".pdf")
    delete_document_points(document_id)
    if file_path.exists():
        file_path.unlink()

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }
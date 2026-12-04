from fastapi import APIRouter, UploadFile, File, HTTPException
import uuid
from pathlib import Path
import shutil
import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client.models import PointStruct

from app.services.embedding import generate_embedding
from app.services.vector_store import store_points


router = APIRouter()

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

project_root = Path(__file__).parent.parent.parent
documents_dir = project_root.joinpath("documents")
documents_dir.mkdir(exist_ok=True, parents=True)

@router.post("/upload", status_code=201)
def read_file(file: UploadFile = File()):
    if file.filename.lower().endswith(".pdf"):
        new_id = uuid.uuid4()
        str_id = str(new_id)
        new_file = str_id + ".pdf"
        file_path = documents_dir.joinpath(new_file)
        with file_path.open("wb") as opened_file:
            shutil.copyfileobj(file.file, opened_file)

        doc = pymupdf.open(file_path)
        extracted_text = []
        for index, page  in enumerate(doc):
            page_number = index + 1
            text = page.get_text()
            extracted_text.append({"page_number": page_number, "text": text})

        counts = doc.page_count
        doc.close()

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

        return {
            "file_name": file.filename,
            "unique_id": str_id,
            "page_count": counts,
            "extracted_text": extracted_text,
            "chunks": chunks
        }
    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file!"
        )

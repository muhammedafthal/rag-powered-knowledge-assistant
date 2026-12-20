from pydantic import BaseModel

class SearchRequest(BaseModel):
    question: str

class DocumentResponse(BaseModel):
    document_id: str
    file_name: str

class UploadDocumentResponse(BaseModel):
    document_id: str
    file_name: str
    page_count: int
    chunk_count: int
    status: str

class SearchResultResponse(BaseModel):
    text: str
    file_name: str
    score: float
    page_number: int
    chunk_index: int

class SearchResponse(BaseModel):
    question: str
    results: list[SearchResultResponse]

class SourceResponse(BaseModel):
    file_name: str
    page_number: int
    chunk_index: int

class AskResponse(BaseModel):
    requested_question: str
    generated_answer: str
    sources: list[SourceResponse]

class DeleteDocumentResponse(BaseModel):
    message: str
    document_id: str
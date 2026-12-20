from fastapi import FastAPI

from app.routes.documents import router

app = FastAPI(
    title="RAG-Powered Knowledge Assistant",
    description="An AI-powered document question-answering application",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "FastAPI is running"}

app.include_router(router, prefix="/documents")
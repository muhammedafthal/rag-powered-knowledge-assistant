# RAG-Powered Knowledge Assistant

An AI-powered document question-answering application built with Retrieval-Augmented Generation (RAG). The goal is to let users upload documents and ask questions based on their content.

## Project Overview

This project is being developed as a backend application using FastAPI. It processes PDF documents, extracts their text, divides the content into smaller chunks, and prepares the data for future semantic search and AI-powered question answering.

## Current Features

- PDF document upload through a REST API.
- PDF file validation.
- Unique document ID generation.
- Local document storage.
- Text extraction using PyMuPDF.
- Page-level text extraction.
- Recursive text chunking.
- Chunk metadata, including document ID, filename, page number, and chunk index.

## Technology Stack

- **Language:** Python
- **Backend:** FastAPI
- **PDF Processing:** PyMuPDF
- **Text Splitting:** LangChain Text Splitters
- **API Documentation:** Swagger UI
- **Version Control:** Git and GitHub

## Project Structure

```text
rag-powered-knowledge-assistant/
│
├── app/
│   ├── main.py
│   └── routes/
│       └── documents.py
│
├── documents/          # Uploaded PDFs (not tracked by Git)
├── tests/
├── .env
├── .gitignore
└── requirements.txt
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/muhammedafthal/rag-powered-knowledge-assistant.git
cd rag-powered-knowledge-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

### 6. Open API documentation

Visit:

http://127.0.0.1:8000/docs

## Current API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check application status |
| POST | `/documents/upload` | Upload and process a PDF document |

The upload endpoint returns document information, extracted page content, and generated text chunks.

## RAG Pipeline — Development Roadmap

The following features are planned:

- [ ] Generate embeddings from document chunks.
- [ ] Store embeddings and metadata in Qdrant.
- [ ] Implement semantic similarity search.
- [ ] Retrieve relevant document chunks.
- [ ] Integrate Gemini for AI-powered answers.
- [ ] Return answers with document source references.
- [ ] Add automated tests.
- [ ] Containerize the application using Docker.

## Project Status

**In Progress**

The PDF ingestion stage is implemented. Embedding generation, vector storage, retrieval, and AI-powered question answering are the next development milestones.

---

Built as a hands-on Applied AI Engineering portfolio project.
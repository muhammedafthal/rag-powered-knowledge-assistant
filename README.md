# RAG-Powered Knowledge Assistant

A FastAPI-based AI application that uses Retrieval-Augmented Generation (RAG) to answer questions from uploaded PDF documents.

## Project Overview

The application extracts text from PDF documents, splits it into smaller chunks, generates vector embeddings, and stores them in Qdrant.

When a user asks a question, the application retrieves relevant document chunks using semantic similarity search and passes them to the Gemini API to generate context-based answers with source references.

It also supports document listing, deletion, duplicate detection, and automated API testing.

## Features

- PDF document upload and validation.
- Duplicate document detection using SHA-256 hashing.
- Unique document ID generation.
- Page-level text extraction using PyMuPDF.
- Recursive text chunking using LangChain.
- Metadata-aware chunking with document ID, filename, page number, and chunk index.
- Vector embedding generation using Sentence Transformers.
- 384-dimensional embeddings using `all-MiniLM-L6-v2`.
- Persistent vector storage using Qdrant.
- Semantic similarity search with score threshold filtering.
- AI-powered question answering using Gemini.
- Source references for generated answers.
- Document listing and deletion.
- Automated API testing using Pytest.
- Interactive API documentation using Swagger UI.

## Technology Stack

- **Language:** Python
- **Backend:** FastAPI
- **LLM:** Google Gemini API
- **PDF Processing:** PyMuPDF
- **Text Splitting:** LangChain Text Splitters
- **Embedding Model:** Sentence Transformers (`all-MiniLM-L6-v2`)
- **Vector Database:** Qdrant
- **Validation:** Pydantic
- **Testing:** Pytest, FastAPI TestClient, unittest.mock
- **API Documentation:** Swagger UI
- **Version Control:** Git and GitHub

## RAG Architecture

```text
PDF Document
     |
     v
Text Extraction
     |
     v
Text Chunking
     |
     v
Embedding Generation
     |
     v
Qdrant Vector Database
     |
     v
User Question
     |
     v
Query Embedding
     |
     v
Semantic Similarity Search
     |
     v
Relevant Document Chunks
     |
     v
Gemini API
     |
     v
Generated Answer + Source References
```

## Project Structure

```text
rag-powered-knowledge-assistant/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── routes/
│   │   └── documents.py
│   │
│   ├── schemas/
│   │   └── documents.py
│   │
│   └── services/
│       ├── embedding.py
│       ├── generation.py
│       ├── vector_store.py
│       └── qdrant_storage/
│
├── documents/
├── tests/
│   ├── __init__.py
│   └── test_documents.py
│
├── .env
├── .gitignore
├── README.md
└── requirements.txt
```

Uploaded documents, local Qdrant storage, and environment variables are excluded from Git.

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

**Windows:**

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file in the project root directory.

Add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

You can obtain an API key from [Google AI Studio](https://aistudio.google.com/apikey).

**Important:** Never commit your `.env` file or API key to GitHub.

### 6. Run the application

```bash
uvicorn app.main:app --reload
```

### 7. Open API documentation

Visit:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check application status |
| POST | `/documents/upload` | Upload and process a PDF document |
| GET | `/documents/` | List uploaded documents |
| POST | `/documents/search` | Perform semantic similarity search |
| POST | `/documents/ask` | Generate an AI-powered answer |
| DELETE | `/documents/{document_id}` | Delete a document and its vectors |

## API Usage

### Upload a Document

**POST** `/documents/upload`

Upload a PDF file using the Swagger UI.

The application validates the file, extracts text, generates embeddings, and stores the document chunks in Qdrant.

### Search Documents

**POST** `/documents/search`

Example request:

```json
{
  "query": "What is the candidate's work experience?"
}
```

Returns relevant document chunks based on semantic similarity.

### Ask a Question

**POST** `/documents/ask`

Example request:

```json
{
  "question": "What is the candidate's experience?"
}
```

The application retrieves relevant chunks and generates an answer using Gemini.

Example response:

```json
{
  "requested_question": "What is the candidate's experience?",
  "generated_answer": "The candidate has 2 years of experience.",
  "sources": [
    {
      "file_name": "resume.pdf",
      "page_number": 1,
      "chunk_index": 0
    }
  ]
}
```

### List Documents

**GET** `/documents/`

Returns the available uploaded documents.

### Delete a Document

**DELETE** `/documents/{document_id}`

Removes the document's vectors from Qdrant and deletes the associated local PDF file.

## Automated Testing

The application includes automated tests using Pytest and FastAPI's TestClient.

External services and document operations are mocked where appropriate to keep tests isolated.

### Run Tests

```bash
python -m pytest -v
```

### Test Coverage

| Feature | Tests |
|---|---:|
| Application Status | 1 |
| Document Listing | 1 |
| Document Upload | 4 |
| Semantic Search | 2 |
| Question Answering | 2 |
| Document Deletion | 2 |
| **Total** | **12** |

### Latest Test Result

```text
12 passed, 5 warnings in 4.80s
```

The warnings are dependency-related deprecation warnings and do not cause test failures.

## Error Handling

- Invalid file type validation.
- Duplicate document detection.
- Empty PDF validation.
- Document not found handling.
- Cleanup of stored files and vectors when document processing fails.

## RAG Pipeline — Development Roadmap

- [x] PDF document upload and validation.
- [x] Duplicate document detection.
- [x] Text extraction and chunking.
- [x] Embedding generation.
- [x] Persistent vector storage in Qdrant.
- [x] Semantic similarity search.
- [x] Relevant document chunk retrieval.
- [x] Gemini API integration.
- [x] Context-based answer generation.
- [x] Document source references.
- [x] Document listing and deletion.
- [x] Automated API testing.
- [ ] Docker containerization.

## Future Improvements

- Docker containerization.
- Hybrid search using semantic and keyword retrieval.
- Retrieval reranking.
- RAG evaluation metrics.
- Cloud deployment.

## Project Status

**Core implementation completed.**

The end-to-end RAG pipeline is functional, and all 12 automated API tests are passing.

---

Built as a hands-on Applied AI Engineering portfolio project.
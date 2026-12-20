from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import patch, MagicMock
import pymupdf
import numpy as np

client = TestClient(app)

def test_home():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "FastAPI is running"

def test_list_documents():
    response = client.get("/documents/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    for document in data:
        assert "document_id" in document
        assert "file_name" in document

def test_upload_invalid_file():
    response = client.post("/documents/upload", files={"file": ("test.txt", b"test content", "text/plain")})
    assert response.status_code == 400

def test_upload_duplicate_document():
    with patch("app.routes.documents.document_exists", return_value=True):
        response = client.post("/documents/upload", files={"file": ("test.pdf", b"test content", "application/pdf")})
        assert response.status_code == 409

def test_upload_document_success(tmp_path):
    doc = pymupdf.open()
    page = doc.new_page()
    text = "Some secret information"
    page.insert_text((50, 50), text)
    pdf_bytes = doc.tobytes()
    doc.close()

    with patch("app.routes.documents.document_exists", return_value=False):
        with patch("app.routes.documents.generate_embedding", return_value=np.zeros(384)):
            with patch("app.routes.documents.store_points", return_value=None):
                with patch("app.routes.documents.documents_dir", tmp_path):
                    response = client.post("/documents/upload", files={"file": ("test.pdf", pdf_bytes, "application/pdf")})
                    assert response.status_code == 201
                    data = response.json()
                    assert data["file_name"] == "test.pdf"
                    assert data["status"] == "uploaded"
                    assert data["page_count"] == 1
                    assert data["chunk_count"] > 0
                    assert "document_id" in data

def test_upload_empty_pdf(tmp_path):
    doc = pymupdf.open()
    page = doc.new_page()
    pdf_bytes = doc.tobytes()
    doc.close()

    with patch("app.routes.documents.document_exists", return_value=False):
        with patch("app.routes.documents.documents_dir", tmp_path):
            with patch("app.routes.documents.delete_document_points"):
                response = client.post("/documents/upload", files={"file": ("test.pdf", pdf_bytes, "application/pdf")})
                assert response.status_code == 400

def test_search_documents():
    with patch("app.routes.documents.generate_embedding", return_value=np.zeros(384)):
        with patch("app.routes.documents.search_points", return_value=[]):
            response = client.post("/documents/search", json={"question": "What is the candidate's experience?"})
            assert response.status_code == 200
            data = response.json()
            assert data["results"] == []

def test_search_documents_with_results():
    mock = MagicMock()
    mock.score = 0.85
    mock.payload = {
        "text": "The candidate has 2 years of experience.",
        "file_name": "resume.pdf",
        "page_number": 1,
        "chunk_index": 0
    }
    with patch("app.routes.documents.generate_embedding", return_value=np.zeros(384)):
        with patch("app.routes.documents.search_points", return_value=[mock]):
            response = client.post("/documents/search", json={"question": "What is the candidate's experience?"})
            assert response.status_code == 200
            data = response.json()
            assert len(data["results"]) == 1
            assert data["results"][0]["file_name"] == "resume.pdf"

def test_ask_documents_no_results():
    with patch("app.routes.documents.generate_embedding", return_value=np.zeros(384)):
        with patch("app.routes.documents.search_points", return_value=[]):
            with patch("app.routes.documents.generate_answer") as mock_generate_answer:
                response = client.post("/documents/ask", json={"question": "What is the candidate's experience?"})
                assert response.status_code == 200
                data = response.json()
                assert data["sources"] == []
                mock_generate_answer.assert_not_called()

def test_ask_documents_with_results():
    mock = MagicMock()
    mock.score = 0.85
    mock.payload = {
        "text": "The candidate has 2 years of experience.",
        "file_name": "resume.pdf",
        "page_number": 1,
        "chunk_index": 0
    }
    with patch("app.routes.documents.generate_embedding", return_value=np.zeros(384)):
        with patch("app.routes.documents.search_points", return_value=[mock]):
            with patch("app.routes.documents.generate_answer") as mock_generate_answer:
                mock_generate_answer.return_value = {
                    "generated_text": "The candidate has 2 years of experience."
                }
                response = client.post("/documents/ask", json={"question": "What is the candidate's experience?"})
                assert response.status_code == 200
                data = response.json()
                assert data["generated_answer"] == "The candidate has 2 years of experience."
                assert len(data["sources"]) == 1
                assert data["sources"][0]["file_name"] == "resume.pdf"

def test_delete_document_success():
    with patch("app.routes.documents.get_all_documents", return_value=[{"document_id": "123", "file_name": "resume.pdf"}]):
        with patch("app.routes.documents.delete_document_points") as mock_delete:
            with patch("app.routes.documents.Path.unlink"):
                response = client.delete("/documents/123")
                assert response.status_code == 200
                data = response.json()
                assert data["message"] == "Document deleted successfully"
                assert data["document_id"] == "123"

                mock_delete.assert_called_once_with("123")

def test_delete_document_not_found():
    with patch("app.routes.documents.get_all_documents", return_value=[]):
        response = client.delete("/documents/123")
        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Document not found"





from fastapi.testclient import TestClient

from app.main import app
from app.api.routes import documents as documents_route
from app.models.document import DocumentMetadata
from app.services import metadata_service


client = TestClient(app)


def test_delete_document(tmp_path, monkeypatch):
    # Use temporary directories for testing.
    documents_dir = tmp_path / "documents"
    metadata_dir = tmp_path / "metadata"

    documents_dir.mkdir()
    metadata_dir.mkdir()

    monkeypatch.setattr(
        documents_route,
        "STORAGE_DIR",
        documents_dir
    )

    monkeypatch.setattr(
        metadata_service,
        "METADATA_DIR",
        metadata_dir
    )

    # Create a sample PDF file.
    document_id = "test-delete-001"
    pdf_path = documents_dir / f"{document_id}.pdf"
    pdf_path.write_bytes(b"sample PDF content")

    # Create and save sample metadata.
    metadata = DocumentMetadata(
        document_id=document_id,
        filename="sample.pdf",
        file_path=str(pdf_path),
        content_type="application/pdf",
        page_count=3
    )

    metadata_service.save_document_metadata(metadata)

    # Send DELETE request.
    response = client.delete(f"/documents/{document_id}")

    # Check the API response.
    assert response.status_code == 200
    assert response.json()["document_id"] == document_id

    # Check that both files were deleted.
    assert not pdf_path.exists()
    assert not (metadata_dir / f"{document_id}.json").exists()


def test_delete_document_not_found():
    # Try deleting a document that doesn't exist.
    response = client.delete("/documents/nonexistent-document")

    # Check that the API returns HTTP 404.
    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."

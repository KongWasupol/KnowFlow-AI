from io import BytesIO

from fastapi.testclient import TestClient
from pypdf import PdfWriter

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


def test_upload_document_cleans_up_when_extraction_fails(
    tmp_path,
    monkeypatch
):
    # Create temporary storage directories.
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

    # Create a valid PDF in memory.
    pdf_buffer = BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.write(pdf_buffer)

    pdf_bytes = pdf_buffer.getvalue()

    # Simulate an extraction failure.
    def mock_extract_pdf_text(file_path):
        raise RuntimeError("Simulated extraction failure.")

    monkeypatch.setattr(
        documents_route,
        "extract_pdf_text",
        mock_extract_pdf_text
    )

    # Use a client that returns HTTP 500 instead of raising the exception.
    test_client = TestClient(
        app,
        raise_server_exceptions=False
    )

    # Upload the PDF.
    response = test_client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.pdf",
                pdf_bytes,
                "application/pdf"
            )
        }
    )

    # The API should return HTTP 500.
    assert response.status_code == 500

    # No PDF or metadata should remain.
    assert list(documents_dir.iterdir()) == []
    assert list(metadata_dir.iterdir()) == []


def test_upload_document_cleans_up_when_metadata_save_fails(
    tmp_path,
    monkeypatch
):
    # Create temporary storage directories.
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

    # Create a valid PDF in memory.
    pdf_buffer = BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.write(pdf_buffer)

    pdf_bytes = pdf_buffer.getvalue()

    # Simulate metadata saving that fails after creating a partial file.
    def mock_save_document_metadata(metadata):
        metadata_path = metadata_dir / f"{metadata.document_id}.json"
        metadata_path.write_text(
            '{"partial": true}',
            encoding="utf-8"
        )
        raise OSError("Simulated metadata save failure.")

    monkeypatch.setattr(
        documents_route,
        "save_document_metadata",
        mock_save_document_metadata
    )

    test_client = TestClient(
        app,
        raise_server_exceptions=False
    )

    # Upload the PDF.
    response = test_client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.pdf",
                pdf_bytes,
                "application/pdf"
            )
        }
    )

    # The API should return HTTP 500.
    assert response.status_code == 500

    # Both directories should be empty.
    assert list(documents_dir.iterdir()) == []
    assert list(metadata_dir.iterdir()) == []

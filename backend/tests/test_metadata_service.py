from app.models.document import DocumentMetadata
from app.services import metadata_service


def test_save_document_metadata(tmp_path, monkeypatch):
    # Use a temporary directory for this test.
    monkeypatch.setattr(
        metadata_service,
        "METADATA_DIR",
        tmp_path
    )

    # Create sample document metadata.
    metadata = DocumentMetadata(
        document_id="test-123",
        filename="sample.pdf",
        file_path="storage/documents/test-123.pdf",
        content_type="application/pdf",
        page_count=3
    )

    # Save the metadata.
    metadata_service.save_document_metadata(metadata)

    # Check that the JSON file was created.
    metadata_file = tmp_path / "test-123.json"
    assert metadata_file.exists()

    # Check that the saved JSON contains the correct information.
    import json

    with metadata_file.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data["document_id"] == "test-123"
    assert saved_data["filename"] == "sample.pdf"
    assert saved_data["page_count"] == 3


def test_get_all_document_metadata(tmp_path, monkeypatch):
    # Use a temporary directory for testing.
    monkeypatch.setattr(
        metadata_service,
        "METADATA_DIR",
        tmp_path
    )

    # Create two sample documents.
    document_1 = DocumentMetadata(
        document_id="test-001",
        filename="document1.pdf",
        file_path="storage/documents/test-001.pdf",
        content_type="application/pdf",
        page_count=3
    )

    document_2 = DocumentMetadata(
        document_id="test-002",
        filename="document2.pdf",
        file_path="storage/documents/test-002.pdf",
        content_type="application/pdf",
        page_count=5
    )

    # Save both documents.
    metadata_service.save_document_metadata(document_1)
    metadata_service.save_document_metadata(document_2)

    # Retrieve all documents.
    documents = metadata_service.get_all_document_metadata()

    # Check the results.
    assert len(documents) == 2

    document_ids = [document.document_id for document in documents]

    assert "test-001" in document_ids
    assert "test-002" in document_ids


def test_get_document_metadata(tmp_path, monkeypatch):
    # Use a temporary directory.
    monkeypatch.setattr(
        metadata_service,
        "METADATA_DIR",
        tmp_path
    )

    # Create sample metadata.
    document = DocumentMetadata(
        document_id="test-003",
        filename="document3.pdf",
        file_path="storage/documents/test-003.pdf",
        content_type="application/pdf",
        page_count=4
    )

    # Save the metadata.
    metadata_service.save_document_metadata(document)

    # Retrieve the document.
    result = metadata_service.get_document_metadata("test-003")

    # Verify the result.
    assert result is not None
    assert result.document_id == "test-003"
    assert result.filename == "document3.pdf"
    assert result.page_count == 4


def test_get_document_metadata_not_found(tmp_path, monkeypatch):
    # Use a temporary directory.
    monkeypatch.setattr(
        metadata_service,
        "METADATA_DIR",
        tmp_path
    )

    # Try to retrieve a document that doesn't exist.
    result = metadata_service.get_document_metadata("missing-document")

    # Verify that None is returned.
    assert result is None


def test_delete_document_metadata(tmp_path, monkeypatch):
    # Use a temporary directory.
    monkeypatch.setattr(
        metadata_service,
        "METADATA_DIR",
        tmp_path
    )

    # Create sample metadata.
    document = DocumentMetadata(
        document_id="test-004",
        filename="document4.pdf",
        file_path="storage/documents/test-004.pdf",
        content_type="application/pdf",
        page_count=4
    )

    # Save the metadata.
    metadata_service.save_document_metadata(document)

    # Delete the metadata.
    result = metadata_service.delete_document_metadata("test-004")

    # Verify deletion succeeded.
    assert result is True
    assert not (tmp_path / "test-004.json").exists()


def test_delete_document_metadata_not_found(tmp_path, monkeypatch):
    # Use a temporary directory.
    monkeypatch.setattr(
        metadata_service,
        "METADATA_DIR",
        tmp_path
    )

    # Try to delete metadata that doesn't exist.
    result = metadata_service.delete_document_metadata("missing-document")

    # Verify deletion failed safely.
    assert result is False

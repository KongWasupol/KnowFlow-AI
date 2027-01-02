import json
from pathlib import Path

from app.models.document import DocumentMetadata


STORAGE_DIR = Path(__file__).resolve().parents[3] / "storage"
METADATA_DIR = STORAGE_DIR / "metadata"


def save_document_metadata(metadata: DocumentMetadata) -> None:
    """
    Save document metadata as a JSON file.
    """

    METADATA_DIR.mkdir(parents=True, exist_ok=True)

    metadata_path = METADATA_DIR / f"{metadata.document_id}.json"

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(
            metadata.model_dump(mode="json"),
            file,
            indent=4,
            ensure_ascii=False
        )


def get_all_document_metadata() -> list[DocumentMetadata]:
    """
    Retrieve metadata for all uploaded documents.
    """

    documents = []

    # Find all JSON metadata files.
    metadata_files = METADATA_DIR.glob("*.json")

    for metadata_file in metadata_files:

        # Read the JSON file.
        with metadata_file.open("r", encoding="utf-8") as file:
            metadata_data = json.load(file)

        # Convert JSON data into a DocumentMetadata object.
        metadata = DocumentMetadata.model_validate(metadata_data)

        documents.append(metadata)

    return documents


def get_document_metadata(document_id: str) -> DocumentMetadata | None:
    """
    Retrieve metadata for one document by its ID.
    """

    # Build the metadata file path.
    metadata_path = METADATA_DIR / f"{document_id}.json"

    # Return None if the metadata file does not exist.
    if not metadata_path.exists():
        return None

    # Read the JSON file.
    with metadata_path.open("r", encoding="utf-8") as file:
        metadata_data = json.load(file)

    # Convert JSON data into a DocumentMetadata object.
    return DocumentMetadata.model_validate(metadata_data)


def delete_document_metadata(document_id: str) -> bool:
    """
    Delete metadata for one document by its ID.

    Returns:
        True if the metadata was deleted.
        False if the metadata was not found.
    """

    # Build the metadata file path.
    metadata_path = METADATA_DIR / f"{document_id}.json"

    # Check whether the metadata file exists.
    if not metadata_path.exists():
        return False

    # Delete the metadata file.
    metadata_path.unlink()

    return True

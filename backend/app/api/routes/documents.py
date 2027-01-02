import tempfile
import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models.document import DocumentMetadata
from app.services.pdf_service import validate_pdf, extract_pdf_text

from app.services.metadata_service import (
    save_document_metadata,
    get_all_document_metadata,
    get_document_metadata,
    delete_document_metadata
)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

STORAGE_DIR = Path(__file__).resolve().parents[4] / "storage" / "documents"
MAX_UPLOAD_SIZE = 20 * 1024 * 1024  # 20 MB

STORAGE_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    # Read the uploaded file with a size limit.
    file_contents = await file.read(MAX_UPLOAD_SIZE + 1)

    # Reject files that exceed the maximum size.
    if len(file_contents) > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail=(
                f"PDF file is too large. Maximum upload size is "
                f"{MAX_UPLOAD_SIZE // (1024 * 1024)} MB."
            )
        )

    # Generate a unique document ID.
    document_id = str(uuid.uuid4())

    # Create a temporary PDF file for validation.
    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            temp_pdf_path = Path(temp_dir) / "upload.pdf"
            temp_pdf_path.write_bytes(file_contents)

            # Validate the uploaded PDF.
            validate_pdf(str(temp_pdf_path))

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except OSError as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the uploaded PDF."
        ) from error

    # Create the permanent storage path.
    saved_file_path = STORAGE_DIR / f"{document_id}.pdf"

    try:
        # Save the validated PDF.
        saved_file_path.write_bytes(file_contents)

        # Extract text from the saved PDF.
        extracted_pages = extract_pdf_text(str(saved_file_path))

        # Create document metadata.
        metadata = DocumentMetadata(
            document_id=document_id,
            filename=file.filename or "uploaded.pdf",
            file_path=str(saved_file_path),
            content_type=file.content_type or "application/pdf",
            page_count=len(extracted_pages)
        )

        # Save document metadata as JSON.
        save_document_metadata(metadata)

    except Exception:
        # Try to remove the PDF without hiding the original error.
        try:
            saved_file_path.unlink(missing_ok=True)
        except OSError:
            pass

        # Try to remove metadata without hiding the original error.
        try:
            delete_document_metadata(document_id)
        except OSError:
            pass

        # Pass the original error to FastAPI.
        raise

    return {
        "document_id": document_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "page_count": len(extracted_pages),
        "pages": extracted_pages,
        "message": "PDF uploaded and processed successfully."
    }


@router.get("/")
async def list_documents():

    # Retrieve all document metadata.
    documents = get_all_document_metadata()

    return {
        "documents": documents,
        "total": len(documents)
    }


@router.get("/{document_id}")
async def get_document(document_id: str):

    # Retrieve document metadata by ID.
    document = get_document_metadata(document_id)

    # Return 404 if the document doesn't exist.
    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return document


@router.delete("/{document_id}")
async def delete_document(document_id: str):

    # Retrieve document metadata.
    document = get_document_metadata(document_id)

    # Return 404 if the document doesn't exist.
    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # Build the PDF file path using the document ID.
    pdf_path = STORAGE_DIR / f"{document_id}.pdf"

    # Delete the PDF file if it exists.
    if pdf_path.exists():
        pdf_path.unlink()

    # Delete the document metadata.
    delete_document_metadata(document_id)

    return {
        "document_id": document_id,
        "message": "Document deleted successfully."
    }

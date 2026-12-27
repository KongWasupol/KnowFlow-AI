import tempfile
import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.pdf_service import validate_pdf, extract_pdf_text


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

STORAGE_DIR = Path(__file__).resolve().parents[4] / "storage"

STORAGE_DIR.mkdir(parents=True, exist_ok=True)

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    # Read the uploaded file.
    file_contents = await file.read()

    # Generate a unique document ID.
    document_id = str(uuid.uuid4())

    # Create a temporary PDF file for validation.
    with tempfile.TemporaryDirectory() as temp_dir:

        temp_pdf_path = Path(temp_dir) / "upload.pdf"
        temp_pdf_path.write_bytes(file_contents)

        # Validate the uploaded PDF.
        try:
            validate_pdf(str(temp_pdf_path))

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            ) from error

    # Create the permanent storage path.
    saved_file_path = STORAGE_DIR / f"{document_id}.pdf"

    # Save the validated PDF.
    saved_file_path.write_bytes(file_contents)

    # Extract text from the saved PDF.
    extracted_pages = extract_pdf_text(str(saved_file_path))

    return {
        "document_id": document_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "page_count": len(extracted_pages),
        "pages": extracted_pages,
        "message": "PDF uploaded and processed successfully."
    }

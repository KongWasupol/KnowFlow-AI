from pathlib import Path
from pypdf import PdfReader
from pypdf.errors import PdfReadError

def validate_pdf(file_path: str) -> bool:
    """
    Validate that a file is a readable, non-empty PDF.

    Args:
        file_path: Path to the PDF file.

    Returns:
        True if the PDF is valid.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is empty or not a valid PDF.
    """

    pdf_path = Path(file_path)

    # Check whether the file exists.
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    # Check whether the file is empty.
    if pdf_path.stat().st_size == 0:
        raise ValueError("PDF file is empty.")

    # Check the PDF file signature.
    with pdf_path.open("rb") as file:
        signature = file.read(5)

    if signature != b"%PDF-":
        raise ValueError("File does not have a valid PDF signature.")

    # Check whether pypdf can read the document.
    try:
        reader = PdfReader(pdf_path, strict=True)

        if reader.is_encrypted:
            raise ValueError("Encrypted PDF files are not supported yet.")

        if len(reader.pages) == 0:
            raise ValueError("PDF contains no pages.")

    except PdfReadError as error:
        raise ValueError("PDF file is corrupted or unreadable.") from error

    return True



def extract_pdf_text(file_path: str) -> list[dict]:
    """
    Extract text from a PDF file, preserving page numbers.

    Args:
        file_path: Path to the PDF file.

    Returns:
        A list of dictionaries containing page numbers and text.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the PDF is corrupted or unreadable.
    """

    pdf_path = Path(file_path)

    # Check whether the file exists.
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    try:
        # Read the PDF.
        reader = PdfReader(pdf_path)

        extracted_pages = []

        # Extract text from each page.
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            extracted_pages.append({
                "page_number": page_number,
                "text": text.strip()
            })

        return extracted_pages

    except PdfReadError as error:
        raise ValueError(
            "PDF file is corrupted or unreadable."
        ) from error

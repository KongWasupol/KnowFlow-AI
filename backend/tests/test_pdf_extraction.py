from pathlib import Path
import pytest
from pypdf import PdfWriter
from app.services.pdf_service import extract_pdf_text, validate_pdf

def test_extract_pdf_text():
    project_root = Path(__file__).resolve().parents[2]

    pdf_path = project_root / "storage" / "sample.pdf"

    extracted_pages = extract_pdf_text(str(pdf_path))

    assert isinstance(extracted_pages, list)
    assert len(extracted_pages) > 0

    for page in extracted_pages:
        assert "page_number" in page
        assert "text" in page
        assert isinstance(page["page_number"], int)
        assert isinstance(page["text"], str)
        assert page["text"].strip() != ""

    print(f"Extracted {len(extracted_pages)} pages.")

    for page in extracted_pages:
        print(f"\nPage {page['page_number']}:")
        print(page["text"][:200])

def test_validate_valid_pdf():
    project_root = Path(__file__).resolve().parents[2]
    pdf_path = project_root / "storage" / "sample.pdf"

    assert validate_pdf(str(pdf_path)) is True


def test_validate_missing_pdf():
    with pytest.raises(FileNotFoundError):
        validate_pdf("storage/nonexistent.pdf")


def test_validate_empty_file(tmp_path):
    empty_file = tmp_path / "empty.pdf"
    empty_file.write_bytes(b"")

    with pytest.raises(ValueError, match="empty"):
        validate_pdf(str(empty_file))


def test_validate_non_pdf_file(tmp_path):
    text_file = tmp_path / "fake.pdf"
    text_file.write_text("This is not a PDF.")

    with pytest.raises(ValueError, match="signature"):
        validate_pdf(str(text_file))

def test_validate_corrupted_pdf(tmp_path):
    corrupted_file = tmp_path / "corrupted.pdf"
    corrupted_file.write_bytes(b"%PDF-1.4\nThis is not a valid PDF.")

    with pytest.raises(ValueError):
        validate_pdf(str(corrupted_file))

def test_validate_encrypted_pdf(tmp_path):
    encrypted_file = tmp_path / "encrypted.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.encrypt("secret")

    with encrypted_file.open("wb") as file:
        writer.write(file)

    with pytest.raises(ValueError, match="Encrypted"):
        validate_pdf(str(encrypted_file))

def test_validate_zero_page_pdf(tmp_path):
    empty_pdf = tmp_path / "zero_pages.pdf"

    writer = PdfWriter()

    with empty_pdf.open("wb") as file:
        writer.write(file)

    with pytest.raises(ValueError, match="no pages"):
        validate_pdf(str(empty_pdf))

def test_extract_pdf_text_missing_file():
    with pytest.raises(FileNotFoundError):
        extract_pdf_text("storage/nonexistent.pdf")


def test_extract_corrupted_pdf(tmp_path):
    corrupted_file = tmp_path / "corrupted.pdf"

    corrupted_file.write_bytes(
        b"%PDF-1.4\nThis is not a valid PDF."
    )

    with pytest.raises(ValueError, match="corrupted or unreadable"):
        extract_pdf_text(str(corrupted_file))

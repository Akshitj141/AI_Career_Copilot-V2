"""Extracts raw text from an uploaded resume PDF.

Kept intentionally simple: PyPDF's page-by-page text extraction is enough
for the vast majority of text-based resumes (i.e. not scanned images).
"""

from typing import BinaryIO
from pypdf import PdfReader

from app.config.settings import get_settings


class PDFExtractionError(Exception):
    pass


def extract_text_from_pdf(file: BinaryIO) -> str:
    """Read an in-memory PDF file object and return its concatenated text.

    `file` is expected to be the object returned by Streamlit's
    `st.file_uploader` (a BytesIO-like stream) — nothing is written to disk.
    """
    settings = get_settings()

    try:
        reader = PdfReader(file)
    except Exception as exc:  # noqa: BLE001
        raise PDFExtractionError(f"Could not read PDF: {exc}") from exc

    if len(reader.pages) == 0:
        raise PDFExtractionError("The uploaded PDF has no pages.")

    if len(reader.pages) > settings.MAX_RESUME_PAGES:
        raise PDFExtractionError(
            f"Resume has {len(reader.pages)} pages; max allowed is "
            f"{settings.MAX_RESUME_PAGES}."
        )

    pages_text = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages_text.append(page_text)

    full_text = "\n".join(pages_text)

    if not full_text.strip():
        raise PDFExtractionError(
            "No extractable text found. The PDF might be a scanned image."
        )

    return full_text

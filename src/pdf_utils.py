"""
PDF text extraction utility.

Used by app.py so users can upload an actual resume PDF instead of
pasting text. Uses pypdf, which handles the vast majority of
text-based (non-scanned) resume PDFs well.
"""

import io
from pypdf import PdfReader


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract all text from a PDF's bytes.
    Returns an empty string if the PDF has no extractable text
    (e.g. it's a scanned image with no OCR layer).
    """
    reader = PdfReader(io.BytesIO(file_bytes))
    text_parts = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)
    return "\n".join(text_parts).strip()

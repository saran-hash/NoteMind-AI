from __future__ import annotations

import re
from typing import Any

import fitz


def normalize_text(text: str) -> str:
    """Normalize extracted PDF text without removing paragraph boundaries."""
    text = (text or "").replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdf_pages(pdf_bytes: bytes) -> list[dict[str, Any]]:
    """Return non-empty, selectable-text pages with their original page numbers.

    Scanned/image-only PDFs need OCR and are reported clearly instead of being
    silently indexed as empty documents.
    """
    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError("The uploaded file is not a valid PDF.") from exc

    pages: list[dict[str, Any]] = []
    try:
        if document.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        for page_number, page in enumerate(document, start=1):
            page_text = normalize_text(page.get_text("text"))
            if page_text:
                pages.append({"page_number": page_number, "text": page_text})
    finally:
        document.close()

    if not pages:
        raise ValueError(
            "No selectable text was found. This may be a scanned PDF; OCR support "
            "is not included in this version."
        )
    return pages


def chunk_text(text: str, max_chars: int = 1200, overlap_chars: int = 200) -> list[str]:
    """Split page text into overlapping chunks, preferring whitespace boundaries."""
    text = normalize_text(text)
    if not text:
        return []
    if max_chars < 1 or overlap_chars < 0 or overlap_chars >= max_chars:
        raise ValueError("Require max_chars > overlap_chars >= 0.")

    chunks: list[str] = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + max_chars, text_length)
        if end < text_length:
            boundary = max(text.rfind("\n", start, end), text.rfind(" ", start, end))
            if boundary > start + int(max_chars * 0.6):
                end = boundary

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = max(start + 1, end - overlap_chars)
        # Avoid beginning the next chunk in the middle of a word.
        while next_start < end and not text[next_start - 1].isspace():
            next_start += 1
        start = next_start

    return chunks

"""Page-level PDF text extraction utilities using PyMuPDF."""

from __future__ import annotations

import re
from typing import Any

import pymupdf

from backend.document_processing.upload_handler import PDF_SIGNATURE

_EXCESS_BLANK_LINES_RE = re.compile(r"\n{3,}")


class PDFTextExtractionError(ValueError):
    """Raised when PDF bytes are invalid, encrypted, or unreadable for extraction."""


def _normalize_page_text(raw_text: str) -> str:
    """Clean edge whitespace while preserving meaningful paragraph breaks."""
    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip(" \t") for line in normalized.split("\n")]
    collapsed = _EXCESS_BLANK_LINES_RE.sub("\n\n", "\n".join(lines))
    return collapsed.strip()


def extract_text_from_pdf(pdf_bytes: bytes) -> dict[str, Any]:
    """Extract text from every page of a PDF while preserving 1-based page numbers.

    Args:
        pdf_bytes: Raw binary content of a PDF document.

    Returns:
        Dictionary containing:
            - ``status``: ``"success"``, ``"partial"``, or ``"no_text"``.
            - ``message``: Clear human-readable extraction summary.
            - ``total_pages``: Total number of pages in the PDF.
            - ``pages_with_text``: Count of pages containing extractable text.
            - ``pages``: Ordered list of ``{"page_number": int, "text": str}`` items.
            - ``total_characters``: Sum of extracted character counts across all pages.
            - ``empty_pages``: Ordered list of 1-based page numbers with no text.

    Raises:
        PDFTextExtractionError: If input bytes are invalid, empty, encrypted,
            corrupted, or contain no pages.
    """
    if not isinstance(pdf_bytes, (bytes, bytearray)):
        raise PDFTextExtractionError("PDF input must be provided as bytes.")

    data = bytes(pdf_bytes)
    if not data:
        raise PDFTextExtractionError("PDF data is empty and cannot be extracted.")

    if not data.startswith(PDF_SIGNATURE):
        raise PDFTextExtractionError(
            "Input data does not begin with a valid PDF header signature."
        )

    pages: list[dict[str, Any]] = []
    empty_pages: list[int] = []
    total_characters = 0

    try:
        with pymupdf.open(stream=data, filetype="pdf") as document:
            if not document.is_pdf:
                raise PDFTextExtractionError("Input data is not a valid PDF document.")
            if document.needs_pass:
                raise PDFTextExtractionError(
                    "This PDF is password-protected or encrypted and cannot be "
                    "extracted without a password."
                )
            if document.page_count <= 0:
                raise PDFTextExtractionError("This PDF contains no readable pages.")

            for page_number, page in enumerate(document, start=1):
                text = _normalize_page_text(page.get_text("text"))
                pages.append({"page_number": page_number, "text": text})
                if text:
                    total_characters += len(text)
                else:
                    empty_pages.append(page_number)
    except PDFTextExtractionError:
        raise
    except (RuntimeError, ValueError, OSError, pymupdf.FileDataError) as exc:
        raise PDFTextExtractionError(
            "Unable to extract text because the PDF could not be read. "
            "The file may be corrupted or unsupported."
        ) from exc

    total_pages = len(pages)
    pages_with_text = total_pages - len(empty_pages)

    if total_characters == 0:
        status = "no_text"
        message = (
            "No extractable text was found in this PDF. It may be blank, scanned, "
            "or image-only. OCR support is not implemented yet."
        )
    elif empty_pages:
        status = "partial"
        empty_list = ", ".join(str(num) for num in empty_pages)
        page_word = "page" if len(empty_pages) == 1 else "pages"
        message = (
            f"Extracted text from {pages_with_text} of {total_pages} pages. "
            f"No extractable text found on {page_word}: {empty_list}."
        )
    else:
        status = "success"
        page_word = "page" if total_pages == 1 else "pages"
        message = f"Extracted text from all {total_pages} {page_word}."

    return {
        "status": status,
        "message": message,
        "total_pages": total_pages,
        "pages_with_text": pages_with_text,
        "pages": pages,
        "total_characters": total_characters,
        "empty_pages": empty_pages,
    }


def format_extracted_text_for_download(
    filename: str,
    extraction: dict[str, Any],
) -> str:
    """Format page-level extraction output as a readable UTF-8 plain-text file."""
    header_lines = [
        f"Document: {filename}",
        f"Total pages: {extraction['total_pages']}",
        f"Pages with text: {extraction['pages_with_text']}",
        f"Empty pages: {len(extraction['empty_pages'])}",
        f"Total characters: {extraction['total_characters']}",
        "",
    ]

    sections: list[str] = ["\n".join(header_lines)]
    for page in extraction["pages"]:
        page_number = page["page_number"]
        text = page["text"]
        body = text if text else "[No extractable text on this page]"
        sections.append(f"--- Page {page_number} ---\n{body}")

    return "\n\n".join(sections) + "\n"

"""Unit tests for page-level PDF text extraction using PyMuPDF."""

from __future__ import annotations

from unittest.mock import patch

import pymupdf
import pytest

from backend.document_processing.text_extractor import (
    PDFTextExtractionError,
    extract_text_from_pdf,
    format_extracted_text_for_download,
)


def _make_pdf_bytes(page_texts: list[str | None]) -> bytes:
    """Create an in-memory PDF where ``None`` entries produce blank pages."""
    with pymupdf.open() as document:
        for text in page_texts:
            page = document.new_page()
            if text is not None:
                page.insert_text((72, 72), text)
        return document.tobytes()


def _make_encrypted_pdf_bytes(user_password: str = "secret") -> bytes:
    """Create a password-protected in-memory PDF."""
    with pymupdf.open() as document:
        document.new_page().insert_text((72, 72), "Protected text")
        return document.tobytes(
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            user_pw=user_password,
            owner_pw="owner-secret",
        )


def _make_image_only_pdf_bytes() -> bytes:
    """Create a PDF containing an embedded raster image and no text layer."""
    pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 80, 40), False)
    pixmap.set_rect(pixmap.irect, (200, 210, 220))
    image_bytes = pixmap.tobytes("png")
    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_image(pymupdf.Rect(72, 72, 232, 152), stream=image_bytes)
        return document.tobytes()


def test_single_page_pdf_extraction() -> None:
    pdf_bytes = _make_pdf_bytes(["Hello DocuMind"])

    result = extract_text_from_pdf(pdf_bytes)

    assert result["status"] == "success"
    assert result["total_pages"] == 1
    assert result["pages_with_text"] == 1
    assert result["empty_pages"] == []
    assert result["pages"] == [{"page_number": 1, "text": "Hello DocuMind"}]
    assert result["total_characters"] == len("Hello DocuMind")


def test_multi_page_pdf_preserves_page_numbers_and_counts() -> None:
    pdf_bytes = _make_pdf_bytes(
        [
            "First page intro\n\nSecond paragraph",
            "Second page body",
            "Third page conclusion",
        ]
    )

    result = extract_text_from_pdf(pdf_bytes)

    assert result["status"] == "success"
    assert result["total_pages"] == 3
    assert result["pages_with_text"] == 3
    assert result["empty_pages"] == []
    assert [page["page_number"] for page in result["pages"]] == [1, 2, 3]
    assert "First page intro" in result["pages"][0]["text"]
    assert "Second paragraph" in result["pages"][0]["text"]
    assert result["pages"][1]["text"] == "Second page body"
    assert result["pages"][2]["text"] == "Third page conclusion"
    expected_chars = sum(len(page["text"]) for page in result["pages"])
    assert result["total_characters"] == expected_chars


def test_empty_page_detection_preserves_original_numbering() -> None:
    pdf_bytes = _make_pdf_bytes(["Page one text", None, "Page three text", "   "])

    result = extract_text_from_pdf(pdf_bytes)

    assert result["status"] == "partial"
    assert result["total_pages"] == 4
    assert result["pages_with_text"] == 2
    assert result["empty_pages"] == [2, 4]
    assert [page["page_number"] for page in result["pages"]] == [1, 2, 3, 4]
    assert result["pages"][1]["text"] == ""
    assert result["pages"][3]["text"] == ""
    assert "2, 4" in result["message"]
    expected_chars = sum(len(page["text"]) for page in result["pages"])
    assert result["total_characters"] == expected_chars


def test_completely_blank_pdf_returns_no_text_status() -> None:
    pdf_bytes = _make_pdf_bytes([None, None])

    result = extract_text_from_pdf(pdf_bytes)

    assert result["status"] == "no_text"
    assert result["total_pages"] == 2
    assert result["pages_with_text"] == 0
    assert result["empty_pages"] == [1, 2]
    assert result["total_characters"] == 0
    assert "ocr" in result["message"].lower()
    assert "scanned" in result["message"].lower()


def test_image_only_pdf_returns_no_text_status() -> None:
    pdf_bytes = _make_image_only_pdf_bytes()

    result = extract_text_from_pdf(pdf_bytes)

    assert result["status"] == "no_text"
    assert result["total_pages"] == 1
    assert result["pages_with_text"] == 0
    assert result["empty_pages"] == [1]
    assert result["total_characters"] == 0
    assert "image-only" in result["message"].lower()


def test_invalid_pdf_bytes_raise_error() -> None:
    with pytest.raises(PDFTextExtractionError, match="bytes"):
        extract_text_from_pdf("not bytes")  # type: ignore[arg-type]

    with pytest.raises(PDFTextExtractionError, match="empty"):
        extract_text_from_pdf(b"")

    with pytest.raises(PDFTextExtractionError, match="PDF header signature"):
        extract_text_from_pdf(b"plain text without pdf header")

    with pytest.raises(PDFTextExtractionError, match="could not be read"):
        extract_text_from_pdf(b"%PDF-1.4\ncorrupted body without valid xref")


def test_encrypted_pdf_raises_extraction_error() -> None:
    encrypted_bytes = _make_encrypted_pdf_bytes()

    with pytest.raises(PDFTextExtractionError, match="password-protected|encrypted"):
        extract_text_from_pdf(encrypted_bytes)


def test_document_is_closed_after_extraction() -> None:
    pdf_bytes = _make_pdf_bytes(["Close check"])
    real_open = pymupdf.open
    opened_docs: list[pymupdf.Document] = []

    def tracking_open(*args: object, **kwargs: object) -> pymupdf.Document:
        doc = real_open(*args, **kwargs)
        opened_docs.append(doc)
        return doc

    with patch("backend.document_processing.text_extractor.pymupdf.open", side_effect=tracking_open):
        result = extract_text_from_pdf(pdf_bytes)

    assert result["status"] == "success"
    assert len(opened_docs) == 1
    assert opened_docs[0].is_closed is True


def test_format_extracted_text_for_download_includes_page_markers() -> None:
    pdf_bytes = _make_pdf_bytes(["Alpha page", None])
    extraction = extract_text_from_pdf(pdf_bytes)

    output = format_extracted_text_for_download("sample.pdf", extraction)

    assert "Document: sample.pdf" in output
    assert "Total pages: 2" in output
    assert "--- Page 1 ---\nAlpha page" in output
    assert "--- Page 2 ---\n[No extractable text on this page]" in output

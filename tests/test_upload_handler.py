"""Unit tests for PDF upload validation and metadata extraction."""

from __future__ import annotations

import io
from typing import Any

import pymupdf
import pytest

from backend.document_processing.upload_handler import (
    DEFAULT_MAX_SIZE_MB,
    PDFValidationError,
    compute_content_hash,
    format_file_size,
    get_pdf_metadata,
    validate_pdf,
)


class FakeUploadedFile(io.BytesIO):
    """Minimal Streamlit UploadedFile stand-in for isolated unit tests."""

    def __init__(
        self,
        data: bytes,
        name: str,
        mime_type: str | None = "application/pdf",
        reported_size: int | None = None,
    ) -> None:
        super().__init__(data)
        self.name = name
        self.type = mime_type
        self.size = len(data) if reported_size is None else reported_size


def _make_pdf_bytes(page_count: int = 1, text_prefix: str = "Sample page") -> bytes:
    """Generate a valid in-memory PDF document using PyMuPDF."""
    with pymupdf.open() as document:
        for index in range(page_count):
            page = document.new_page()
            page.insert_text((72, 72), f"{text_prefix} {index + 1}")
        return document.tobytes()


def _make_encrypted_pdf_bytes(user_password: str = "secret") -> bytes:
    """Generate a password-protected in-memory PDF document using PyMuPDF."""
    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((72, 72), "Protected content")
        return document.tobytes(
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            user_pw=user_password,
            owner_pw="owner-secret",
        )


def test_valid_pdf_passes_validation() -> None:
    pdf_bytes = _make_pdf_bytes(page_count=3)
    uploaded = FakeUploadedFile(pdf_bytes, name="research_paper.pdf")

    result = validate_pdf(uploaded)

    assert result.is_valid is True
    assert result.filename == "research_paper.pdf"
    assert result.page_count == 3
    assert result.size_bytes == len(pdf_bytes)
    assert result.formatted_size == format_file_size(len(pdf_bytes))
    assert result.content_hash == compute_content_hash(pdf_bytes)


def test_valid_pdf_without_mime_type_passes() -> None:
    pdf_bytes = _make_pdf_bytes(page_count=1)
    uploaded = FakeUploadedFile(pdf_bytes, name="no_mime.pdf", mime_type=None)

    result = validate_pdf(uploaded)

    assert result.is_valid is True
    assert result.page_count == 1


def test_rejects_non_pdf_extension() -> None:
    pdf_bytes = _make_pdf_bytes(page_count=1)
    uploaded = FakeUploadedFile(pdf_bytes, name="notes.txt", mime_type="application/pdf")

    with pytest.raises(PDFValidationError, match=r"Only \.pdf files"):
        validate_pdf(uploaded)


def test_rejects_unsupported_mime_type() -> None:
    pdf_bytes = _make_pdf_bytes(page_count=1)
    uploaded = FakeUploadedFile(pdf_bytes, name="doc.pdf", mime_type="text/plain")

    with pytest.raises(PDFValidationError, match="unsupported content type"):
        validate_pdf(uploaded)


def test_rejects_non_pdf_renamed_with_pdf_extension() -> None:
    fake_pdf = FakeUploadedFile(
        b"This is plain text disguised as a PDF.",
        name="renamed.pdf",
        mime_type="application/pdf",
    )

    with pytest.raises(PDFValidationError, match="valid PDF file signature"):
        validate_pdf(fake_pdf)


def test_rejects_empty_pdf() -> None:
    empty_pdf = FakeUploadedFile(b"", name="empty.pdf", mime_type="application/pdf")

    with pytest.raises(PDFValidationError, match="empty"):
        validate_pdf(empty_pdf)


def test_rejects_corrupted_pdf_with_valid_header() -> None:
    corrupted = FakeUploadedFile(
        b"%PDF-1.4\n%%corrupted binary payload without xref table",
        name="corrupt.pdf",
        mime_type="application/pdf",
    )

    with pytest.raises(PDFValidationError, match="could not be opened"):
        validate_pdf(corrupted)


def test_rejects_encrypted_password_protected_pdf() -> None:
    encrypted_bytes = _make_encrypted_pdf_bytes(user_password="demo-password")
    uploaded = FakeUploadedFile(encrypted_bytes, name="locked.pdf")

    with pytest.raises(PDFValidationError, match="password-protected|encrypted"):
        validate_pdf(uploaded)


def test_rejects_file_exceeding_default_size_limit_by_metadata() -> None:
    oversized_bytes = _make_pdf_bytes(page_count=1)
    reported_size = (DEFAULT_MAX_SIZE_MB * 1024 * 1024) + 1
    uploaded = FakeUploadedFile(
        oversized_bytes,
        name="huge.pdf",
        reported_size=reported_size,
    )

    with pytest.raises(PDFValidationError, match=f"{DEFAULT_MAX_SIZE_MB} MB"):
        validate_pdf(uploaded)


def test_rejects_file_exceeding_size_limit_by_actual_stream_bytes() -> None:
    # Omit reported size mismatch so validation must catch actual payload bytes.
    pdf_bytes = _make_pdf_bytes(page_count=2)
    uploaded: Any = io.BytesIO(pdf_bytes)
    uploaded.name = "over_limit.pdf"
    uploaded.type = "application/pdf"

    with pytest.raises(PDFValidationError, match="maximum allowed size"):
        validate_pdf(uploaded, max_size_mb=0.0005)


def test_rejects_none_and_invalid_max_size() -> None:
    with pytest.raises(PDFValidationError, match="No file"):
        validate_pdf(None)

    pdf_bytes = _make_pdf_bytes(page_count=1)
    uploaded = FakeUploadedFile(pdf_bytes, name="valid.pdf")
    with pytest.raises(ValueError, match="greater than zero"):
        validate_pdf(uploaded, max_size_mb=0)


def test_get_pdf_metadata_and_stream_position_preserved() -> None:
    pdf_bytes = _make_pdf_bytes(page_count=4)
    uploaded = FakeUploadedFile(pdf_bytes, name="report.pdf")
    uploaded.seek(7)

    metadata = get_pdf_metadata(uploaded)

    assert metadata == {
        "filename": "report.pdf",
        "size_bytes": len(pdf_bytes),
        "formatted_size": format_file_size(len(pdf_bytes)),
        "page_count": 4,
    }
    assert uploaded.tell() == 7


def test_validate_pdf_preserves_stream_position() -> None:
    pdf_bytes = _make_pdf_bytes(page_count=2)
    uploaded = FakeUploadedFile(pdf_bytes, name="seek_check.pdf")
    uploaded.seek(5)

    result = validate_pdf(uploaded)

    assert result.page_count == 2
    assert uploaded.tell() == 5


def test_duplicate_content_produces_identical_hash() -> None:
    pdf_bytes = _make_pdf_bytes(page_count=2, text_prefix="Duplicate check")
    other_bytes = _make_pdf_bytes(page_count=2, text_prefix="Different document")

    first = validate_pdf(FakeUploadedFile(pdf_bytes, name="first.pdf"))
    duplicate = validate_pdf(FakeUploadedFile(pdf_bytes, name="renamed_copy.pdf"))
    different = validate_pdf(FakeUploadedFile(other_bytes, name="other.pdf"))

    assert first.content_hash == duplicate.content_hash
    assert first.content_hash != different.content_hash


def test_sanitizes_path_segments_in_filename() -> None:
    pdf_bytes = _make_pdf_bytes(page_count=1)
    uploaded = FakeUploadedFile(pdf_bytes, name=r"..\..\temp\nested/sample.pdf")

    result = validate_pdf(uploaded)

    assert result.filename == "sample.pdf"


def test_format_file_size_units() -> None:
    assert format_file_size(512) == "512 B"
    assert format_file_size(2048) == "2.0 KB"
    assert format_file_size(3 * 1024 * 1024) == "3.00 MB"
    with pytest.raises(ValueError, match="negative"):
        format_file_size(-1)

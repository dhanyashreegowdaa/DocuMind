"""PDF upload validation and lightweight metadata extraction using PyMuPDF."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pymupdf

DEFAULT_MAX_SIZE_MB: int = 20
PDF_SIGNATURE: bytes = b"%PDF-"
_ALLOWED_EXTENSION: str = ".pdf"
_ALLOWED_MIME_TYPE: str = "application/pdf"
_BYTES_PER_MB: int = 1024 * 1024


class PDFValidationError(ValueError):
    """Raised when an uploaded file fails PDF validation checks."""

    def __init__(self, message: str, filename: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.filename = filename


@dataclass(frozen=True)
class PDFValidationResult:
    """Structured result returned when a PDF passes all validation checks."""

    is_valid: bool
    filename: str
    message: str
    content_hash: str
    size_bytes: int
    formatted_size: str
    page_count: int


def format_file_size(size_bytes: int) -> str:
    """Format a byte count into a human-readable string."""
    if size_bytes < 0:
        raise ValueError("File size cannot be negative.")
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < _BYTES_PER_MB:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / _BYTES_PER_MB:.2f} MB"


def compute_content_hash(data: bytes) -> str:
    """Return a stable SHA-256 hex digest for duplicate-upload detection."""
    return hashlib.sha256(data).hexdigest()


def _extract_filename(uploaded_file: Any) -> str:
    """Extract a safe basename from an uploaded file-like object."""
    raw_name = getattr(uploaded_file, "name", None)
    if not isinstance(raw_name, str) or not raw_name.strip():
        return ""
    # Normalize both slash styles so Windows/POSIX paths never leak directory parts.
    return Path(raw_name.replace("\\", "/")).name.strip()


def _normalize_mime_type(uploaded_file: Any) -> str:
    """Return a lowercased MIME type without parameters, or empty string if absent."""
    raw_mime = getattr(uploaded_file, "type", None)
    if not isinstance(raw_mime, str):
        return ""
    return raw_mime.split(";", 1)[0].strip().lower()


def read_uploaded_bytes(uploaded_file: Any, max_bytes: int | None = None) -> bytes:
    """Read bytes from an uploaded file-like object while preserving stream position.

    If ``max_bytes`` is provided, at most ``max_bytes + 1`` bytes are read so callers
    can detect oversized uploads without loading arbitrarily large payloads into memory.
    """
    if uploaded_file is None or not hasattr(uploaded_file, "read"):
        raise PDFValidationError("No readable file object was provided.")

    can_seek = hasattr(uploaded_file, "seek") and callable(uploaded_file.seek)
    can_tell = hasattr(uploaded_file, "tell") and callable(uploaded_file.tell)

    original_position: int | None = None
    try:
        if can_tell:
            original_position = uploaded_file.tell()
        if can_seek:
            uploaded_file.seek(0)

        data = uploaded_file.read() if max_bytes is None else uploaded_file.read(max_bytes + 1)
    except PDFValidationError:
        raise
    except Exception as exc:
        raise PDFValidationError(
            "Unable to read the uploaded file stream.",
            filename=_extract_filename(uploaded_file) or None,
        ) from exc
    finally:
        if can_seek and original_position is not None:
            try:
                uploaded_file.seek(original_position)
            except Exception:
                pass

    if not isinstance(data, (bytes, bytearray)):
        raise PDFValidationError(
            "Uploaded file did not return binary content.",
            filename=_extract_filename(uploaded_file) or None,
        )
    return bytes(data)


def _open_and_count_pages(data: bytes, filename: str) -> int:
    """Validate readability and encryption with PyMuPDF and return the page count.

    Page text is never extracted. The PyMuPDF document is always closed via context
    management.
    """
    try:
        with pymupdf.open(stream=data, filetype="pdf") as document:
            if not document.is_pdf:
                raise PDFValidationError(
                    f"'{filename}' is not a valid PDF document.",
                    filename=filename,
                )
            if document.needs_pass:
                raise PDFValidationError(
                    f"'{filename}' is password-protected or encrypted and cannot be "
                    "opened without a password.",
                    filename=filename,
                )
            page_count = int(document.page_count)
    except PDFValidationError:
        raise
    except (RuntimeError, ValueError, OSError, pymupdf.FileDataError) as exc:
        raise PDFValidationError(
            f"'{filename}' could not be opened as a valid PDF. "
            "The file may be corrupted or unsupported.",
            filename=filename,
        ) from exc

    if page_count <= 0:
        raise PDFValidationError(
            f"'{filename}' contains no readable pages.",
            filename=filename,
        )
    return page_count


def validate_pdf(
    uploaded_file: Any,
    max_size_mb: int | float = DEFAULT_MAX_SIZE_MB,
) -> PDFValidationResult:
    """Validate an uploaded PDF file before accepting it into the session.

    Checks performed:
    1. Non-empty file object and filename ending with ``.pdf``.
    2. MIME type equals ``application/pdf`` when provided (never relied on alone).
    3. Non-empty payload within ``max_size_mb`` (default 20 MB).
    4. Content begins with the PDF header signature (``%PDF-``).
    5. PyMuPDF can open the stream without a password and confirms at least one page.

    Returns:
        PDFValidationResult: Metadata summary when validation succeeds.

    Raises:
        PDFValidationError: When any validation check fails.
    """
    if max_size_mb <= 0:
        raise ValueError("max_size_mb must be greater than zero.")

    if uploaded_file is None:
        raise PDFValidationError("No file was provided for validation.")

    filename = _extract_filename(uploaded_file)
    if not filename:
        raise PDFValidationError("The uploaded file is missing a valid filename.")

    if Path(filename).suffix.lower() != _ALLOWED_EXTENSION:
        raise PDFValidationError(
            f"'{filename}' is not a PDF file. Only .pdf files are accepted.",
            filename=filename,
        )

    mime_type = _normalize_mime_type(uploaded_file)
    if mime_type and mime_type != _ALLOWED_MIME_TYPE:
        raise PDFValidationError(
            f"'{filename}' has an unsupported content type ({mime_type}). "
            "Only application/pdf files are accepted.",
            filename=filename,
        )

    max_size_bytes = int(max_size_mb * _BYTES_PER_MB)
    reported_size = getattr(uploaded_file, "size", None)
    if isinstance(reported_size, int) and reported_size > max_size_bytes:
        raise PDFValidationError(
            f"'{filename}' exceeds the maximum allowed size of {max_size_mb} MB "
            f"({format_file_size(reported_size)}).",
            filename=filename,
        )

    data = read_uploaded_bytes(uploaded_file, max_bytes=max_size_bytes)
    size_bytes = len(data)
    if size_bytes == 0:
        raise PDFValidationError(
            f"'{filename}' is empty (0 B) and cannot be uploaded.",
            filename=filename,
        )
    if size_bytes > max_size_bytes:
        raise PDFValidationError(
            f"'{filename}' exceeds the maximum allowed size of {max_size_mb} MB.",
            filename=filename,
        )

    if not data.startswith(PDF_SIGNATURE):
        raise PDFValidationError(
            f"'{filename}' does not have a valid PDF file signature. "
            "Please upload an authentic PDF document.",
            filename=filename,
        )

    page_count = _open_and_count_pages(data, filename)
    formatted_size = format_file_size(size_bytes)
    content_hash = compute_content_hash(data)

    return PDFValidationResult(
        is_valid=True,
        filename=filename,
        message=f"Validated '{filename}' ({page_count} page{'s' if page_count != 1 else ''}, {formatted_size}).",
        content_hash=content_hash,
        size_bytes=size_bytes,
        formatted_size=formatted_size,
        page_count=page_count,
    )


def get_pdf_metadata(uploaded_file: Any) -> dict[str, str | int]:
    """Extract lightweight metadata for a PDF without reading page text.

    Preserves the stream position of ``uploaded_file`` and closes the PyMuPDF
    document safely after reading the page count.

    Returns:
        dict containing ``filename``, ``size_bytes``, ``formatted_size``,
        and ``page_count``.
    """
    if uploaded_file is None:
        raise PDFValidationError("No file was provided to extract metadata.")

    filename = _extract_filename(uploaded_file) or "document.pdf"
    data = read_uploaded_bytes(uploaded_file)
    size_bytes = len(data)
    if size_bytes == 0:
        raise PDFValidationError(
            f"'{filename}' is empty (0 B).",
            filename=filename,
        )
    if not data.startswith(PDF_SIGNATURE):
        raise PDFValidationError(
            f"'{filename}' does not have a valid PDF file signature.",
            filename=filename,
        )

    page_count = _open_and_count_pages(data, filename)
    return {
        "filename": filename,
        "size_bytes": size_bytes,
        "formatted_size": format_file_size(size_bytes),
        "page_count": page_count,
    }

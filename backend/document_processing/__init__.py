"""Document ingestion and validation utilities for DocuMind."""

from backend.document_processing.upload_handler import (
    DEFAULT_MAX_SIZE_MB,
    PDF_SIGNATURE,
    PDFValidationError,
    PDFValidationResult,
    compute_content_hash,
    format_file_size,
    get_pdf_metadata,
    read_uploaded_bytes,
    validate_pdf,
)

__all__ = [
    "DEFAULT_MAX_SIZE_MB",
    "PDF_SIGNATURE",
    "PDFValidationError",
    "PDFValidationResult",
    "compute_content_hash",
    "format_file_size",
    "get_pdf_metadata",
    "read_uploaded_bytes",
    "validate_pdf",
]

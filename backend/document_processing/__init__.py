"""Document ingestion, validation, extraction, and chunking utilities for DocuMind."""

from backend.document_processing.chunker import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    chunk_document,
)
from backend.document_processing.text_extractor import (
    PDFTextExtractionError,
    extract_text_from_pdf,
    format_extracted_text_for_download,
)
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
    "DEFAULT_CHUNK_OVERLAP",
    "DEFAULT_CHUNK_SIZE",
    "DEFAULT_MAX_SIZE_MB",
    "PDFTextExtractionError",
    "PDF_SIGNATURE",
    "PDFValidationError",
    "PDFValidationResult",
    "chunk_document",
    "compute_content_hash",
    "extract_text_from_pdf",
    "format_extracted_text_for_download",
    "format_file_size",
    "get_pdf_metadata",
    "read_uploaded_bytes",
    "validate_pdf",
]

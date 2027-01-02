"""Overlapping page-preserving text chunking utilities for DocuMind."""

from __future__ import annotations

import re
from typing import Any

DEFAULT_CHUNK_SIZE: int = 500
DEFAULT_CHUNK_OVERLAP: int = 100

_HORIZONTAL_WS_RE = re.compile(r"[ \t]+")
_EXCESS_BLANK_LINES_RE = re.compile(r"\n{3,}")
_SENTENCE_END_RE = re.compile(r"[.!?](?=\s|$)")


def _validate_parameters(chunk_size: int, overlap: int) -> None:
    """Validate chunk_size and overlap configuration values."""
    if isinstance(chunk_size, bool) or not isinstance(chunk_size, int):
        raise ValueError("chunk_size must be an integer.")
    if isinstance(overlap, bool) or not isinstance(overlap, int):
        raise ValueError("overlap must be an integer.")
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")
    if overlap < 0:
        raise ValueError("overlap must be non-negative.")
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size.")


def _clean_text(text: str) -> str:
    """Normalize whitespace while preserving meaningful paragraph breaks."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned_lines = [_HORIZONTAL_WS_RE.sub(" ", line).strip() for line in normalized.split("\n")]
    collapsed = _EXCESS_BLANK_LINES_RE.sub("\n\n", "\n".join(cleaned_lines))
    return collapsed.strip()


def _find_split_position(text: str, start: int, max_end: int, min_end: int) -> int:
    """Choose a natural split position inside text[min_end:max_end].

    Priority order:
    1. Paragraph boundary (``\\n\\n``)
    2. Sentence ending (``.``, ``!``, or ``?`` followed by whitespace or end)
    3. Line break (``\\n``)
    4. Space character
    5. Hard cut at ``max_end``
    """
    window = text[min_end:max_end]

    para_idx = window.rfind("\n\n")
    if para_idx != -1:
        return min_end + para_idx

    last_sentence_end = -1
    for match in _SENTENCE_END_RE.finditer(window):
        last_sentence_end = match.end()
    if last_sentence_end != -1:
        return min_end + last_sentence_end

    newline_idx = window.rfind("\n")
    if newline_idx != -1:
        return min_end + newline_idx

    space_idx = window.rfind(" ")
    if space_idx != -1:
        return min_end + space_idx

    return max_end


def _compute_next_start(text: str, start: int, end: int, overlap: int) -> int:
    """Compute the next sliding-window start while keeping meaningful overlap."""
    if overlap == 0:
        next_start = end
    else:
        raw_next_start = max(start + 1, end - overlap)
        next_start = raw_next_start

        # Snap backward to a word boundary when landing mid-word so overlap stays
        # intact without slicing words apart.
        if (
            raw_next_start > start + 1
            and raw_next_start < len(text)
            and not text[raw_next_start].isspace()
            and not text[raw_next_start - 1].isspace()
        ):
            prev_ws = max(
                text.rfind(" ", start + 1, raw_next_start),
                text.rfind("\n", start + 1, raw_next_start),
            )
            if prev_ws != -1:
                next_start = prev_ws + 1

    while next_start < len(text) and text[next_start].isspace():
        next_start += 1

    if next_start <= start:
        return end
    return next_start


def _split_page_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split a single cleaned page string into overlapping chunks <= chunk_size."""
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    length = len(text)
    start = 0

    while start < length:
        while start < length and text[start].isspace():
            start += 1
        if start >= length:
            break

        max_end = min(start + chunk_size, length)
        if max_end >= length:
            tail = text[start:length].strip()
            if tail:
                chunks.append(tail)
            break

        # Keep split candidates far enough forward that the next overlapped window
        # strictly advances beyond the current start position.
        min_end = min(max_end, max(start + overlap + 1, start + chunk_size // 2))
        split_at = _find_split_position(text, start, max_end, min_end)
        chunk_text = text[start:split_at].strip()

        if not chunk_text:
            chunk_text = text[start:max_end].strip()
            split_at = max_end

        if chunk_text:
            chunks.append(chunk_text)

        next_start = _compute_next_start(text, start, split_at, overlap)
        if next_start <= start:
            next_start = max_end
        start = next_start

    return chunks


def chunk_document(
    pages: list[dict[str, Any]],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
    document_id: str | None = None,
) -> list[dict[str, Any]]:
    """Split structured page-level text into overlapping chunks with provenance.

    Each PDF page is chunked independently so chunks never merge content from
    unrelated pages and always retain their original 1-based page number.

    Args:
        pages: Sequence of page dicts containing ``page_number`` and ``text``.
        chunk_size: Maximum character length of each emitted chunk (default 500).
        overlap: Target character overlap between consecutive chunks on the same
            page (default 100). Must satisfy ``0 <= overlap < chunk_size``.
        document_id: Optional document identifier (such as a SHA-256 content hash).
            A per-page ``document_id`` field takes precedence if present.

    Returns:
        Ordered list of chunk dictionaries containing ``chunk_id``,
        ``chunk_index``, ``page_number``, ``text``, ``character_count``,
        and ``document_id``.

    Raises:
        ValueError: If ``chunk_size``, ``overlap``, or ``pages`` are invalid.
    """
    _validate_parameters(chunk_size, overlap)

    if isinstance(pages, (str, bytes, bytearray)) or not isinstance(pages, list):
        raise ValueError("pages must be a list of page dictionaries.")

    chunks: list[dict[str, Any]] = []
    chunk_index = 0

    for page in pages:
        if not isinstance(page, dict):
            raise ValueError("Each item in pages must be a dictionary.")

        page_number = page.get("page_number")
        if isinstance(page_number, bool) or not isinstance(page_number, int) or page_number < 1:
            raise ValueError("Each page must include a 1-based integer page_number.")

        raw_text = page.get("text", "")
        if not isinstance(raw_text, str):
            raise ValueError(f"Text for page {page_number} must be a string.")

        cleaned_text = _clean_text(raw_text)
        if not cleaned_text:
            continue

        resolved_doc_id = str(page.get("document_id") or document_id or "").strip()
        id_prefix = resolved_doc_id if resolved_doc_id else "doc"

        for chunk_text in _split_page_text(cleaned_text, chunk_size, overlap):
            chunk_id = f"{id_prefix}_p{page_number}_c{chunk_index}"
            chunks.append(
                {
                    "chunk_id": chunk_id,
                    "chunk_index": chunk_index,
                    "page_number": page_number,
                    "text": chunk_text,
                    "character_count": len(chunk_text),
                    "document_id": resolved_doc_id,
                }
            )
            chunk_index += 1

    return chunks

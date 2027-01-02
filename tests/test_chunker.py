"""Unit tests for overlapping page-preserving document text chunking."""

from __future__ import annotations

import pytest

from backend.document_processing.chunker import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    chunk_document,
)


def _suffix_prefix_overlap(left: str, right: str) -> int:
    """Return the length of the longest suffix of left matching a prefix of right."""
    max_len = min(len(left), len(right))
    for length in range(max_len, 0, -1):
        if left.endswith(right[:length]):
            return length
    return 0


def test_short_one_page_document_creates_single_chunk() -> None:
    pages = [{"page_number": 1, "text": "  Short single page document.  "}]

    chunks = chunk_document(pages, document_id="doc_short")

    assert len(chunks) == 1
    chunk = chunks[0]
    assert chunk["chunk_index"] == 0
    assert chunk["page_number"] == 1
    assert chunk["text"] == "Short single page document."
    assert chunk["character_count"] == len(chunk["text"])
    assert chunk["document_id"] == "doc_short"
    assert chunk["chunk_id"] == "doc_short_p1_c0"


def test_long_document_splits_into_multiple_chunks_with_overlap() -> None:
    paragraph = (
        "DocuMind transforms lengthy PDF reports into searchable knowledge. "
        "Each sentence preserves clear meaning across chunk boundaries so retrieval "
        "models retain important context during semantic search. "
    )
    long_text = "\n\n".join(f"Section {i}: {paragraph}" for i in range(1, 8))
    pages = [{"page_number": 1, "text": long_text}]

    chunks = chunk_document(
        pages,
        chunk_size=DEFAULT_CHUNK_SIZE,
        overlap=DEFAULT_CHUNK_OVERLAP,
        document_id="doc_long",
    )

    assert len(chunks) >= 3
    for chunk in chunks:
        assert 0 < len(chunk["text"]) <= DEFAULT_CHUNK_SIZE
        assert chunk["character_count"] == len(chunk["text"])
        assert chunk["page_number"] == 1

    # Consecutive chunks must share meaningful overlapping boundary text.
    for prev_chunk, next_chunk in zip(chunks, chunks[1:]):
        overlap_len = _suffix_prefix_overlap(prev_chunk["text"], next_chunk["text"])
        assert overlap_len >= DEFAULT_CHUNK_OVERLAP - 20


def test_exact_overlap_on_unbroken_text() -> None:
    raw = "".join(f"{i:04d}" for i in range(300))  # 1,200 chars with no whitespace
    chunks = chunk_document(
        [{"page_number": 1, "text": raw}],
        chunk_size=500,
        overlap=100,
        document_id="doc_dense",
    )

    assert [chunk["character_count"] for chunk in chunks] == [500, 500, 400]
    assert chunks[0]["text"][400:] == chunks[1]["text"][:100]
    assert chunks[1]["text"][400:] == chunks[2]["text"][:100]
    assert chunks[0]["text"] == raw[0:500]
    assert chunks[1]["text"] == raw[400:900]
    assert chunks[2]["text"] == raw[800:1200]


def test_maximum_chunk_size_is_respected_and_tail_is_preserved() -> None:
    unique_ending = "FINAL_SENTENCE_MUST_NOT_BE_LOST."
    body = " ".join(f"word{i}" for i in range(260))
    text = f"{body} {unique_ending}"

    chunks = chunk_document(
        [{"page_number": 2, "text": text}],
        chunk_size=300,
        overlap=60,
        document_id="doc_tail",
    )

    assert len(chunks) > 1
    assert all(len(chunk["text"]) <= 300 for chunk in chunks)
    assert chunks[-1]["text"].endswith(unique_ending)
    assert chunks[-1]["page_number"] == 2


def test_multiple_pages_handled_separately_and_preserve_page_numbers() -> None:
    pages = [
        {"page_number": 1, "text": "Alpha page sentence one. " * 15},
        {"page_number": 3, "text": "Gamma page marker text only."},
        {"page_number": 5, "text": "Epsilon final page text."},
    ]

    chunks = chunk_document(pages, chunk_size=200, overlap=40, document_id="doc_multi")

    assert all(chunk["page_number"] in {1, 3, 5} for chunk in chunks)
    assert [chunk["chunk_index"] for chunk in chunks] == list(range(len(chunks)))

    page_1_chunks = [c for c in chunks if c["page_number"] == 1]
    page_3_chunks = [c for c in chunks if c["page_number"] == 3]
    page_5_chunks = [c for c in chunks if c["page_number"] == 5]

    assert len(page_1_chunks) >= 2
    assert all("Gamma" not in c["text"] for c in page_1_chunks)
    assert page_3_chunks[0]["text"] == "Gamma page marker text only."
    assert page_5_chunks[0]["text"] == "Epsilon final page text."


def test_empty_pages_are_skipped_without_affecting_numbering() -> None:
    pages = [
        {"page_number": 1, "text": "   \n\t  "},
        {"page_number": 2, "text": "Meaningful content on page two."},
        {"page_number": 3, "text": ""},
        {"page_number": 4, "text": "Meaningful content on page four."},
    ]

    chunks = chunk_document(pages, document_id="doc_sparse")

    assert [c["page_number"] for c in chunks] == [2, 4]
    assert [c["chunk_index"] for c in chunks] == [0, 1]


def test_completely_empty_document_returns_empty_list() -> None:
    assert chunk_document([], document_id="doc_none") == []
    assert (
        chunk_document(
            [{"page_number": 1, "text": ""}, {"page_number": 2, "text": "   \n\n  "}],
            document_id="doc_blank",
        )
        == []
    )


@pytest.mark.parametrize("bad_chunk_size", [0, -100, True, "500"])
def test_invalid_chunk_size_rejected(bad_chunk_size: object) -> None:
    with pytest.raises(ValueError, match="chunk_size"):
        chunk_document(
            [{"page_number": 1, "text": "Sample text."}],
            chunk_size=bad_chunk_size,  # type: ignore[arg-type]
        )


@pytest.mark.parametrize("bad_overlap", [-1, 500, 600, False, "100"])
def test_invalid_overlap_rejected(bad_overlap: object) -> None:
    with pytest.raises(ValueError, match="overlap"):
        chunk_document(
            [{"page_number": 1, "text": "Sample text."}],
            chunk_size=500,
            overlap=bad_overlap,  # type: ignore[arg-type]
        )


def test_unique_chunk_ids_and_separate_document_ids_retained() -> None:
    pages = [
        {"page_number": 1, "text": "Shared source sentence. " * 25},
        {"page_number": 2, "text": "Second page sentence. " * 15},
    ]

    chunks_a = chunk_document(pages, chunk_size=220, overlap=40, document_id="hash_doc_alpha")
    chunks_b = chunk_document(pages, chunk_size=220, overlap=40, document_id="hash_doc_beta")

    ids_a = [c["chunk_id"] for c in chunks_a]
    ids_b = [c["chunk_id"] for c in chunks_b]

    assert len(ids_a) == len(set(ids_a))
    assert len(ids_b) == len(set(ids_b))
    assert set(ids_a).isdisjoint(set(ids_b))
    assert all(c["document_id"] == "hash_doc_alpha" for c in chunks_a)
    assert all(c["document_id"] == "hash_doc_beta" for c in chunks_b)


def test_per_page_document_id_takes_precedence() -> None:
    pages = [
        {"page_number": 1, "text": "Doc A text", "document_id": "doc_a"},
        {"page_number": 1, "text": "Doc B text", "document_id": "doc_b"},
    ]

    chunks = chunk_document(pages, document_id="fallback_doc")

    assert chunks[0]["document_id"] == "doc_a"
    assert chunks[1]["document_id"] == "doc_b"
    assert chunks[0]["chunk_id"] != chunks[1]["chunk_id"]


def test_cleans_whitespace_and_preserves_paragraphs() -> None:
    pages = [
        {
            "page_number": 1,
            "text": "  First   line\twith   tabs.\r\n\r\n\r\nSecond   paragraph.  ",
        }
    ]

    chunks = chunk_document(pages, document_id="doc_ws")

    assert chunks[0]["text"] == "First line with tabs.\n\nSecond paragraph."

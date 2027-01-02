"""Reusable UI components and page views for the DocuMind Streamlit frontend."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

import streamlit as st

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
    PDFValidationError,
    get_pdf_metadata,
    read_uploaded_bytes,
    validate_pdf,
)
from frontend import APP_NAME, APP_STATUS, APP_TAGLINE, APP_VERSION

VIEW_WORKSPACE = "workspace"
VIEW_DOCUMENTS = "documents"
VIEW_CONVERSATIONS = "conversations"
VIEW_SETTINGS = "settings"
VIEW_ABOUT = "about"

_NAV_ITEMS: list[tuple[str, str, str]] = [
    (VIEW_WORKSPACE, "Workspace", ":material/space_dashboard:"),
    (VIEW_DOCUMENTS, "My Documents", ":material/description:"),
    (VIEW_CONVERSATIONS, "Recent Conversations", ":material/history:"),
    (VIEW_SETTINGS, "Settings", ":material/settings:"),
    (VIEW_ABOUT, "About DocuMind", ":material/info:"),
]

_LOGO_SVG = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<path d="M14 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7l-5-5Z" '
    'stroke="#FFFFFF" stroke-width="1.9" stroke-linejoin="round"/>'
    '<path d="M14 2v5h5" stroke="#93C5FD" stroke-width="1.9" stroke-linejoin="round"/>'
    '<path d="M9 13h6M9 17h4" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>'
    '</svg>'
)

_EMPTY_DOC_SVG = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<path d="M14 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7l-5-5Z" '
    'stroke="currentColor" stroke-width="1.75" stroke-linejoin="round"/>'
    '<path d="M14 2v5h5" stroke="currentColor" stroke-width="1.75" stroke-linejoin="round"/>'
    '</svg>'
)

_EMPTY_CHAT_SVG = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<path d="M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v10Z" '
    'stroke="currentColor" stroke-width="1.75" stroke-linejoin="round"/>'
    '</svg>'
)

_EXAMPLE_PROMPTS = [
    "Summarize the key findings",
    "List important dates and metrics",
    "Explain the methodology section",
]

_TECH_STACK = [
    "Python",
    "Streamlit",
    "PyMuPDF",
    "Sentence Transformers",
    "ChromaDB",
    "LangChain",
    "python-dotenv",
]

_BACKEND_PENDING_NOTICE = (
    "**System notice (backend not connected):** Document question answering is not "
    "active yet. Once the PDF processing, vector indexing, and LLM integration "
    "pipeline are connected, DocuMind will return grounded answers with references "
    "to the source text."
)


def _render_html(markup: str) -> None:
    """Render HTML flush-left so CommonMark never treats indented lines as code."""
    cleaned = "\n".join(line.lstrip() for line in markup.splitlines()).strip()
    st.markdown(cleaned, unsafe_allow_html=True)


def _badge_html(text: str, variant: str = "neutral", dot: bool = False) -> str:
    """Return an inline pill badge HTML snippet."""
    safe_text = html.escape(text)
    dot_markup = ""
    if dot:
        dot_color = "amber" if variant == "amber" else "blue" if variant == "blue" else "slate"
        dot_markup = f'<span class="dm-dot dm-dot-{dot_color}"></span>'
    return f'<span class="dm-badge dm-badge-{variant}">{dot_markup}{safe_text}</span>'


def init_session_state() -> None:
    """Initialize default Streamlit session state values."""
    defaults: dict[str, Any] = {
        "active_view": VIEW_WORKSPACE,
        "messages": [],
        "uploaded_documents": {},
        "extracted_texts": {},
        "document_chunks": {},
        "selected_document_id": None,
        "upload_feedback": [],
        "show_doc_info": True,
        "show_guide": True,
        "show_examples": True,
        "uploader_nonce": 0,
        "settings_nonce": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _clear_uploaded_documents() -> None:
    """Remove all uploaded PDFs, extractions, and chunks from the current session."""
    st.session_state["uploaded_documents"] = {}
    st.session_state["extracted_texts"] = {}
    st.session_state["document_chunks"] = {}
    st.session_state["selected_document_id"] = None
    st.session_state["upload_feedback"] = []
    st.session_state["uploader_nonce"] += 1


def _remove_document(content_hash: str) -> None:
    """Remove a single document along with its cached extraction and chunks."""
    documents: dict[str, dict[str, Any]] = st.session_state["uploaded_documents"]
    removed = documents.pop(content_hash, None)
    st.session_state["extracted_texts"].pop(content_hash, None)
    st.session_state["document_chunks"].pop(content_hash, None)
    if st.session_state.get("selected_document_id") == content_hash:
        st.session_state["selected_document_id"] = next(iter(documents), None)
    if removed is not None:
        st.session_state["upload_feedback"] = [
            {
                "level": "info",
                "message": f"Removed '{removed['filename']}' from the current session.",
            }
        ]


def _sync_selected_document(widget_key: str) -> None:
    """Keep selected_document_id aligned before columns rerender."""
    st.session_state["selected_document_id"] = st.session_state[widget_key]


def _document_status_meta(doc_id: str) -> tuple[str, str, str]:
    """Return (badge_text, badge_variant, row_status_label) for a session document."""
    chunk_record = st.session_state.get("document_chunks", {}).get(doc_id)
    if chunk_record is not None:
        count = len(chunk_record["chunks"])
        label = f"{count} chunk" if count == 1 else f"{count} chunks"
        return ("Chunked", "blue", f"Chunked ({label})")
    extraction = st.session_state.get("extracted_texts", {}).get(doc_id)
    if extraction is None:
        return ("Not extracted", "amber", "Validated · Not extracted")
    status = extraction.get("status")
    if status == "success":
        return ("Text extracted", "blue", "Text extracted")
    if status == "partial":
        return ("Partial text", "amber", "Extracted (empty pages)")
    return ("No text found", "amber", "No extractable text")


def _page_label(page_count: int) -> str:
    """Return a singular/plural page count label."""
    return f"{page_count} page" if page_count == 1 else f"{page_count} pages"


def _process_uploaded_files(uploaded_files: list[Any]) -> None:
    """Validate uploaded PDFs, deduplicate by content hash, and save to session state."""
    documents: dict[str, dict[str, Any]] = st.session_state["uploaded_documents"]
    feedback: list[dict[str, str]] = []

    for uploaded_file in uploaded_files:
        try:
            result = validate_pdf(uploaded_file, max_size_mb=DEFAULT_MAX_SIZE_MB)
        except PDFValidationError as exc:
            feedback.append({"level": "error", "message": exc.message})
            continue

        if result.content_hash in documents:
            existing_name = documents[result.content_hash]["filename"]
            feedback.append(
                {
                    "level": "warning",
                    "message": (
                        f"Skipped duplicate '{result.filename}': identical content is "
                        f"already uploaded as '{existing_name}'."
                    ),
                }
            )
            continue

        try:
            metadata = get_pdf_metadata(uploaded_file)
            pdf_bytes = read_uploaded_bytes(
                uploaded_file,
                max_bytes=DEFAULT_MAX_SIZE_MB * 1024 * 1024,
            )
        except PDFValidationError as exc:
            feedback.append({"level": "error", "message": exc.message})
            continue

        documents[result.content_hash] = {
            "id": result.content_hash,
            "content_hash": result.content_hash,
            "filename": str(metadata["filename"]),
            "file_type": "PDF",
            "mime_type": "application/pdf",
            "size_bytes": int(metadata["size_bytes"]),
            "formatted_size": str(metadata["formatted_size"]),
            "page_count": int(metadata["page_count"]),
            "data": pdf_bytes,
            "status": "Validated · Not processed",
        }

        if st.session_state.get("selected_document_id") is None:
            st.session_state["selected_document_id"] = result.content_hash

        feedback.append(
            {
                "level": "success",
                "message": (
                    f"Uploaded '{metadata['filename']}' "
                    f"({_page_label(int(metadata['page_count']))}, "
                    f"{metadata['formatted_size']})."
                ),
            }
        )

    st.session_state["upload_feedback"] = feedback
    st.session_state["uploader_nonce"] += 1


def _render_upload_feedback() -> None:
    """Display validation feedback messages from the most recent upload action."""
    feedback: list[dict[str, str]] = st.session_state.get("upload_feedback", [])
    if not feedback:
        return

    for item in feedback:
        level = item.get("level", "info")
        message = item.get("message", "")
        if level == "success":
            st.success(message, icon=":material/check_circle:")
        elif level == "warning":
            st.warning(message, icon=":material/warning:")
        elif level == "error":
            st.error(message, icon=":material/error:")
        else:
            st.info(message, icon=":material/info:")


def _start_new_conversation() -> None:
    """Reset the current unsaved chat thread and return to the workspace."""
    st.session_state["messages"] = []
    st.session_state["active_view"] = VIEW_WORKSPACE


def render_page_header(
    title: str,
    subtitle: str,
    badge_text: str | None = None,
    badge_variant: str = "amber",
) -> None:
    """Render a consistent SaaS page header with optional status badge."""
    badge_block = _badge_html(badge_text, variant=badge_variant, dot=True) if badge_text else ""
    _render_html(
        f"""
        <div class="dm-page-header">
        <div>
        <h1 class="dm-page-title">{html.escape(title)}</h1>
        <p class="dm-page-subtitle">{html.escape(subtitle)}</p>
        </div>
        {badge_block}
        </div>
        """
    )


def render_empty_state(
    title: str,
    description: str,
    icon_svg: str = _EMPTY_DOC_SVG,
    large: bool = False,
) -> None:
    """Render a reusable minimal empty-state panel."""
    size_class = " dm-empty-lg" if large else ""
    _render_html(
        f"""
        <div class="dm-empty{size_class}">
        <div class="dm-empty-icon">{icon_svg}</div>
        <p class="dm-empty-title">{html.escape(title)}</p>
        <p class="dm-empty-desc">{html.escape(description)}</p>
        </div>
        """
    )


def render_sidebar() -> str:
    """Render the navigation sidebar and return the active view identifier."""
    with st.sidebar:
        _render_html(
            f"""
            <div class="dm-brand">
            <div class="dm-brand-mark">{_LOGO_SVG}</div>
            <div class="dm-brand-text">
            <span class="dm-brand-name">{html.escape(APP_NAME)}</span>
            <span class="dm-brand-tagline">{html.escape(APP_TAGLINE)}</span>
            </div>
            </div>
            """
        )

        with st.container(key="dm_nav_cta"):
            if st.button(
                "New Conversation",
                icon=":material/add:",
                use_container_width=True,
                type="primary",
                key="btn_new_conversation",
            ):
                _start_new_conversation()
                st.rerun()

        _render_html('<div class="dm-sidebar-label">Navigation</div>')

        current_view: str = st.session_state["active_view"]
        for view_id, label, icon in _NAV_ITEMS:
            container_key = (
                f"dm_nav_active_{view_id}"
                if current_view == view_id
                else f"dm_nav_item_{view_id}"
            )
            with st.container(key=container_key):
                if st.button(
                    label,
                    icon=icon,
                    use_container_width=True,
                    type="secondary",
                    key=f"nav_btn_{view_id}",
                ):
                    if current_view != view_id:
                        st.session_state["active_view"] = view_id
                        st.rerun()

        st.divider()

        _render_html(
            f"""
            <div class="dm-sidebar-footer">
            <div class="dm-sidebar-footer-row">
            <span>Version</span>
            <span class="dm-sidebar-version">{html.escape(APP_VERSION)}</span>
            </div>
            <div class="dm-sidebar-status">
            <span class="dm-dot dm-dot-amber"></span>
            <span>{html.escape(APP_STATUS)}</span>
            </div>
            </div>
            """
        )

    return st.session_state["active_view"]


def render_document_upload(key_prefix: str = "workspace") -> None:
    """Render the multi-PDF upload section backed by real validation."""
    with st.container(border=True, key=f"dm_card_upload_{key_prefix}"):
        badge = _badge_html(f"PDF only · Max {DEFAULT_MAX_SIZE_MB} MB", variant="blue")
        _render_html(
            f"""
            <div class="dm-card-header">
            <p class="dm-card-title">Upload Documents</p>
            {badge}
            </div>
            <p class="dm-card-desc">
            Upload one or more PDF documents. Each file is verified for format,
            signature, readability, password protection, and size (up to
            {DEFAULT_MAX_SIZE_MB} MB). Files remain in this session only and are not
            saved to disk or parsed for text yet.
            </p>
            """
        )

        uploader_key = f"pdf_uploader_{key_prefix}_{st.session_state['uploader_nonce']}"
        uploaded_files = st.file_uploader(
            "Upload one or more PDF documents (max 20 MB each)",
            type=["pdf"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            key=uploader_key,
        )

        if uploaded_files:
            _process_uploaded_files(uploaded_files)
            st.rerun()

        _render_upload_feedback()

        doc_count = len(st.session_state.get("uploaded_documents", {}))
        count_label = f"{doc_count} file" if doc_count == 1 else f"{doc_count} files"
        _render_html(
            f"""
            <div class="dm-meta-strip">
            <span><strong>Accepted:</strong> PDF (.pdf)</span>
            <span><strong>Limit:</strong> {DEFAULT_MAX_SIZE_MB} MB per file</span>
            <span><strong>In session:</strong> {count_label}</span>
            <span><strong>Storage:</strong> Session memory only</span>
            </div>
            """
        )


def render_document_info_panel() -> None:
    """Render metadata for the selected validated PDF, or an empty state."""
    documents: dict[str, dict[str, Any]] = st.session_state.get("uploaded_documents", {})

    with st.container(border=True, key="dm_card_doc_info"):
        if not documents:
            status_badge = _badge_html("No document", variant="neutral", dot=True)
            _render_html(
                f"""
                <div class="dm-card-header">
                <p class="dm-card-title">Document Information</p>
                {status_badge}
                </div>
                <div class="dm-kv-list">
                <div class="dm-kv-row">
                <span class="dm-kv-label">Document name</span>
                <span class="dm-kv-value dm-kv-empty">None uploaded</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">File type</span>
                <span class="dm-kv-value dm-kv-empty">&mdash;</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">Number of pages</span>
                <span class="dm-kv-value dm-kv-empty">&mdash;</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">Processing status</span>
                <span class="dm-kv-value dm-kv-empty">Waiting for upload</span>
                </div>
                </div>
                <div class="dm-footnote">
                Upload a valid PDF to inspect its file size and page count. Text
                extraction and indexing are not implemented yet.
                </div>
                """
            )
            return

        doc_ids = list(documents.keys())
        selected_id = st.session_state.get("selected_document_id")
        if selected_id not in documents:
            selected_id = doc_ids[0]
            st.session_state["selected_document_id"] = selected_id

        badge_text, badge_variant, status_label = _document_status_meta(selected_id)
        status_badge = _badge_html(badge_text, variant=badge_variant, dot=True)
        _render_html(
            f"""
            <div class="dm-card-header">
            <p class="dm-card-title">Document Information</p>
            {status_badge}
            </div>
            """
        )

        if len(doc_ids) > 1:
            selector_key = "doc_info_selector"
            st.selectbox(
                "Inspect document",
                options=doc_ids,
                index=doc_ids.index(selected_id),
                format_func=lambda doc_id: documents[doc_id]["filename"],
                key=selector_key,
                on_change=_sync_selected_document,
                args=(selector_key,),
            )

        doc = documents[selected_id]
        safe_name = html.escape(doc["filename"])
        safe_size = html.escape(doc["formatted_size"])
        safe_pages = html.escape(_page_label(doc["page_count"]))
        safe_status = html.escape(status_label)

        _render_html(
            f"""
            <div class="dm-kv-list">
            <div class="dm-kv-row">
            <span class="dm-kv-label">Document name</span>
            <span class="dm-kv-value" title="{safe_name}">{safe_name}</span>
            </div>
            <div class="dm-kv-row">
            <span class="dm-kv-label">File type</span>
            <span class="dm-kv-value">PDF (.pdf)</span>
            </div>
            <div class="dm-kv-row">
            <span class="dm-kv-label">File size</span>
            <span class="dm-kv-value">{safe_size}</span>
            </div>
            <div class="dm-kv-row">
            <span class="dm-kv-label">Number of pages</span>
            <span class="dm-kv-value">{safe_pages}</span>
            </div>
            <div class="dm-kv-row">
            <span class="dm-kv-label">Processing status</span>
            <span class="dm-kv-value">{safe_status}</span>
            </div>
            </div>
            <div class="dm-footnote">
            Stored in session memory only. Embeddings, vector search, and AI question
            answering are not active yet.
            </div>
            """
        )


def _render_document_list(key_prefix: str, compact: bool = True) -> None:
    """Render uploaded session documents with metadata and remove controls."""
    documents: dict[str, dict[str, Any]] = st.session_state.get("uploaded_documents", {})

    if not documents:
        render_empty_state(
            title="No documents uploaded",
            description=(
                "Upload one or more valid PDF files to see their name, size, and page "
                "count here during your session."
            ),
            icon_svg=_EMPTY_DOC_SVG,
            large=not compact,
        )
        return

    for doc_id, doc in list(documents.items()):
        safe_name = html.escape(doc["filename"])
        safe_size = html.escape(doc["formatted_size"])
        safe_pages = html.escape(_page_label(doc["page_count"]))
        badge_text, badge_variant, status_label = _document_status_meta(doc_id)

        if compact:
            info_col, btn_col = st.columns([4.2, 0.9], vertical_alignment="center")
            with info_col:
                _render_html(
                    f"""
                    <div class="dm-doc-item-card">
                    <div class="dm-doc-item-top">
                    <span class="dm-pdf-pill">PDF</span>
                    <span class="dm-doc-name" title="{safe_name}">{safe_name}</span>
                    </div>
                    <div class="dm-doc-item-meta">
                    <span>{safe_size}</span>
                    <span>&middot;</span>
                    <span>{safe_pages}</span>
                    <span>&middot;</span>
                    <span>{html.escape(badge_text)}</span>
                    </div>
                    </div>
                    """
                )
            with btn_col:
                if st.button(
                    "",
                    icon=":material/delete_outline:",
                    help=f"Remove {doc['filename']}",
                    key=f"remove_{key_prefix}_{doc_id[:12]}",
                    use_container_width=True,
                ):
                    _remove_document(doc_id)
                    st.rerun()
        else:
            status_pill = _badge_html(status_label, variant=badge_variant, dot=True)
            info_col, btn_col = st.columns([5.0, 1.0], vertical_alignment="center")
            with info_col:
                _render_html(
                    f"""
                    <div class="dm-doc-item-card">
                    <div class="dm-doc-item-top">
                    <span class="dm-pdf-pill">PDF</span>
                    <span class="dm-doc-name" title="{safe_name}">{safe_name}</span>
                    {status_pill}
                    </div>
                    <div class="dm-doc-lib-meta">
                    <span><strong>Size:</strong> {safe_size}</span>
                    <span><strong>Pages:</strong> {safe_pages}</span>
                    <span><strong>Storage:</strong> Session memory</span>
                    </div>
                    </div>
                    """
                )
            with btn_col:
                if st.button(
                    "Remove",
                    icon=":material/delete_outline:",
                    key=f"remove_{key_prefix}_{doc_id[:12]}",
                    use_container_width=True,
                ):
                    _remove_document(doc_id)
                    st.rerun()


def render_text_extraction_panel(key_prefix: str = "workspace") -> None:
    """Render on-demand page-level PDF text extraction with metrics and download."""
    documents: dict[str, dict[str, Any]] = st.session_state.get("uploaded_documents", {})
    extracted_texts: dict[str, dict[str, Any]] = st.session_state.get("extracted_texts", {})

    with st.container(border=True, key=f"dm_card_extraction_{key_prefix}"):
        if not documents:
            status_badge = _badge_html("No document", variant="neutral", dot=True)
            _render_html(
                f"""
                <div class="dm-card-header">
                <p class="dm-card-title">Text Extraction</p>
                {status_badge}
                </div>
                <p class="dm-card-desc">
                Extract readable text page by page while preserving original page numbers.
                </p>
                """
            )
            render_empty_state(
                title="No document selected for extraction",
                description=(
                    "Upload a valid PDF above, then extract its text to inspect page-level "
                    "content, empty pages, and character counts."
                ),
                icon_svg=_EMPTY_DOC_SVG,
            )
            return

        doc_ids = list(documents.keys())
        selected_id = st.session_state.get("selected_document_id")
        if selected_id not in documents:
            selected_id = doc_ids[0]
            st.session_state["selected_document_id"] = selected_id

        badge_text, badge_variant, _ = _document_status_meta(selected_id)
        status_badge = _badge_html(badge_text, variant=badge_variant, dot=True)
        _render_html(
            f"""
            <div class="dm-card-header">
            <p class="dm-card-title">Text Extraction</p>
            {status_badge}
            </div>
            <p class="dm-card-desc">
            Extract text from every page using PyMuPDF. Results are cached in this
            session so reruns do not re-process the document.
            </p>
            """
        )

        # Avoid duplicating the Document Information selector on the workspace view.
        show_selector = len(doc_ids) > 1 and (
            key_prefix != "workspace" or not st.session_state.get("show_doc_info", True)
        )
        if show_selector:
            selector_key = f"extract_selector_{key_prefix}"
            st.selectbox(
                "Document to extract",
                options=doc_ids,
                index=doc_ids.index(selected_id),
                format_func=lambda doc_id: documents[doc_id]["filename"],
                key=selector_key,
                on_change=_sync_selected_document,
                args=(selector_key,),
            )

        doc = documents[selected_id]
        extraction = extracted_texts.get(selected_id)
        safe_name = html.escape(doc["filename"])
        safe_pages = html.escape(_page_label(doc["page_count"]))

        _render_html(
            f"""
            <div class="dm-doc-item-card" style="margin-bottom: 0.65rem;">
            <div class="dm-doc-item-top">
            <span class="dm-pdf-pill">PDF</span>
            <span class="dm-doc-name" title="{safe_name}">{safe_name}</span>
            </div>
            <div class="dm-doc-item-meta">
            <span>{html.escape(doc["formatted_size"])}</span>
            <span>&middot;</span>
            <span>{safe_pages}</span>
            </div>
            </div>
            """
        )

        if extraction is None:
            if st.button(
                "Extract Text",
                icon=":material/text_snippet:",
                type="primary",
                key=f"btn_extract_{key_prefix}_{selected_id[:12]}",
            ):
                try:
                    extracted_texts[selected_id] = extract_text_from_pdf(doc["data"])
                    st.session_state["document_chunks"].pop(selected_id, None)
                except PDFTextExtractionError as exc:
                    st.error(str(exc), icon=":material/error:")
                else:
                    st.rerun()
            return

        status = extraction["status"]
        message = extraction["message"]
        if status == "success":
            st.success(message, icon=":material/check_circle:")
        else:
            st.warning(message, icon=":material/warning:")

        empty_pages: list[int] = extraction["empty_pages"]
        _render_html(
            f"""
            <div class="dm-metric-grid">
            <div class="dm-metric-card">
            <div class="dm-metric-label">Total Pages</div>
            <div class="dm-metric-value">{extraction["total_pages"]}</div>
            </div>
            <div class="dm-metric-card">
            <div class="dm-metric-label">Total Characters</div>
            <div class="dm-metric-value">{extraction["total_characters"]:,}</div>
            </div>
            <div class="dm-metric-card">
            <div class="dm-metric-label">Pages with Text</div>
            <div class="dm-metric-value">{extraction["pages_with_text"]}</div>
            </div>
            <div class="dm-metric-card">
            <div class="dm-metric-label">Empty Pages</div>
            <div class="dm-metric-value">{len(empty_pages)}</div>
            </div>
            </div>
            """
        )

        if empty_pages:
            empty_numbers = ", ".join(str(num) for num in empty_pages)
            st.caption(f"Pages with no extractable text: {empty_numbers}")

        action_cols = st.columns([1.6, 1.1, 2.3])
        with action_cols[0]:
            if extraction["total_characters"] > 0:
                download_name = f"{Path(doc['filename']).stem}_extracted.txt"
                download_payload = format_extracted_text_for_download(
                    doc["filename"],
                    extraction,
                )
                st.download_button(
                    "Download .txt",
                    data=download_payload,
                    file_name=download_name,
                    mime="text/plain; charset=utf-8",
                    icon=":material/download:",
                    use_container_width=True,
                    key=f"btn_download_txt_{key_prefix}_{selected_id[:12]}",
                )
        with action_cols[1]:
            if st.button(
                "Re-extract",
                icon=":material/refresh:",
                use_container_width=True,
                key=f"btn_reextract_{key_prefix}_{selected_id[:12]}",
            ):
                try:
                    extracted_texts[selected_id] = extract_text_from_pdf(doc["data"])
                    st.session_state["document_chunks"].pop(selected_id, None)
                except PDFTextExtractionError as exc:
                    st.error(str(exc), icon=":material/error:")
                else:
                    st.rerun()

        st.markdown("**Extracted text by page**")
        for page in extraction["pages"]:
            page_number = page["page_number"]
            page_text = page["text"]
            if page_text:
                label = f"Page {page_number} · {len(page_text):,} chars"
            else:
                label = f"Page {page_number} · No extractable text"
            with st.expander(label, expanded=(page_number == 1 and bool(page_text))):
                if page_text:
                    st.code(page_text, language=None, wrap_lines=True)
                else:
                    st.caption(
                        "No extractable text was found on this page. It may be blank, "
                        "scanned, or image-only (OCR is not implemented yet)."
                    )


def render_chunking_panel(key_prefix: str = "workspace") -> None:
    """Render on-demand overlapping text chunking for extracted PDF documents."""
    documents: dict[str, dict[str, Any]] = st.session_state.get("uploaded_documents", {})
    extracted_texts: dict[str, dict[str, Any]] = st.session_state.get("extracted_texts", {})
    document_chunks: dict[str, dict[str, Any]] = st.session_state.get("document_chunks", {})

    with st.container(border=True, key=f"dm_card_chunking_{key_prefix}"):
        if not documents:
            badge = _badge_html("No document", variant="neutral", dot=True)
            _render_html(
                f"""
                <div class="dm-card-header">
                <p class="dm-card-title">Text Chunking</p>
                {badge}
                </div>
                <p class="dm-card-desc">
                Split extracted page text into overlapping chunks while preserving page
                provenance and document identifiers.
                </p>
                """
            )
            render_empty_state(
                title="No extracted document ready to chunk",
                description=(
                    "Upload a PDF and extract its text first, then generate overlapping "
                    "chunks for inspection here."
                ),
                icon_svg=_EMPTY_DOC_SVG,
            )
            return

        selected_id = st.session_state.get("selected_document_id")
        if selected_id not in documents:
            selected_id = next(iter(documents))
            st.session_state["selected_document_id"] = selected_id

        doc = documents[selected_id]
        extraction = extracted_texts.get(selected_id)
        cached_chunk_entry = document_chunks.get(selected_id)

        if cached_chunk_entry is not None:
            chunk_badge = _badge_html(
                f"{len(cached_chunk_entry['chunks'])} chunks",
                variant="blue",
                dot=True,
            )
        elif extraction is None:
            chunk_badge = _badge_html("Extraction required", variant="neutral", dot=True)
        elif extraction["total_characters"] == 0:
            chunk_badge = _badge_html("No text to chunk", variant="amber", dot=True)
        else:
            chunk_badge = _badge_html("Ready to chunk", variant="amber", dot=True)

        _render_html(
            f"""
            <div class="dm-card-header">
            <p class="dm-card-title">Text Chunking</p>
            {chunk_badge}
            </div>
            <p class="dm-card-desc">
            Create overlapping, boundary-aware chunks from extracted page text. Each
            chunk retains its original 1-based page number and document ID.
            </p>
            """
        )

        if extraction is None:
            render_empty_state(
                title="Extract text before chunking",
                description=(
                    f"Run Text Extraction on '{doc['filename']}' to unlock document chunking."
                ),
                icon_svg=_EMPTY_DOC_SVG,
            )
            return

        if extraction["total_characters"] == 0:
            render_empty_state(
                title="No extractable text available",
                description=(
                    "This document has no extractable text to split into chunks. "
                    "Scanned or image-only PDFs require OCR (not implemented yet)."
                ),
                icon_svg=_EMPTY_DOC_SVG,
            )
            return

        ctrl_size, ctrl_overlap, ctrl_btn = st.columns(
            [1.2, 1.2, 1.2],
            vertical_alignment="bottom",
        )
        with ctrl_size:
            chunk_size = int(
                st.number_input(
                    "Chunk size (chars)",
                    min_value=50,
                    max_value=4000,
                    value=DEFAULT_CHUNK_SIZE,
                    step=50,
                    key=f"chunk_size_{key_prefix}_{selected_id[:12]}",
                )
            )
        with ctrl_overlap:
            overlap = int(
                st.number_input(
                    "Overlap (chars)",
                    min_value=0,
                    max_value=3999,
                    value=DEFAULT_CHUNK_OVERLAP,
                    step=25,
                    key=f"chunk_overlap_{key_prefix}_{selected_id[:12]}",
                )
            )

        invalid_config = overlap >= chunk_size
        button_label = "Re-chunk" if cached_chunk_entry is not None else "Chunk Document"
        with ctrl_btn:
            run_chunking = st.button(
                button_label,
                icon=":material/segment:",
                type="primary" if cached_chunk_entry is None else "secondary",
                use_container_width=True,
                disabled=invalid_config,
                key=f"btn_chunk_{key_prefix}_{selected_id[:12]}",
            )

        if invalid_config:
            st.warning(
                "Overlap must be smaller than chunk size.",
                icon=":material/warning:",
            )
        elif run_chunking:
            try:
                generated_chunks = chunk_document(
                    extraction["pages"],
                    chunk_size=chunk_size,
                    overlap=overlap,
                    document_id=selected_id,
                )
            except ValueError as exc:
                st.error(str(exc), icon=":material/error:")
            else:
                document_chunks[selected_id] = {
                    "chunk_size": chunk_size,
                    "overlap": overlap,
                    "chunks": generated_chunks,
                }
                st.rerun()

        if cached_chunk_entry is None:
            st.caption(
                f"Default settings: {DEFAULT_CHUNK_SIZE} character chunk size with "
                f"{DEFAULT_CHUNK_OVERLAP} character overlap. Click Chunk Document to generate chunks."
            )
            return

        chunks: list[dict[str, Any]] = cached_chunk_entry["chunks"]
        applied_size: int = cached_chunk_entry["chunk_size"]
        applied_overlap: int = cached_chunk_entry["overlap"]

        _render_html(
            f"""
            <div class="dm-metric-grid" style="grid-template-columns: repeat(3, minmax(0, 1fr));">
            <div class="dm-metric-card">
            <div class="dm-metric-label">Total Chunks</div>
            <div class="dm-metric-value">{len(chunks)}</div>
            </div>
            <div class="dm-metric-card">
            <div class="dm-metric-label">Chunk Size</div>
            <div class="dm-metric-value">{applied_size} chars</div>
            </div>
            <div class="dm-metric-card">
            <div class="dm-metric-label">Overlap</div>
            <div class="dm-metric-value">{applied_overlap} chars</div>
            </div>
            </div>
            """
        )

        if not invalid_config and (chunk_size != applied_size or overlap != applied_overlap):
            st.caption(
                f"Displayed chunks use {applied_size} chars / {applied_overlap} overlap. "
                "Click Re-chunk to apply the updated settings."
            )

        if not chunks:
            render_empty_state(
                title="No chunks generated",
                description="No non-empty text segments were produced from this document.",
                icon_svg=_EMPTY_DOC_SVG,
            )
            return

        st.markdown("**Chunk previews**")
        for chunk in chunks:
            chunk_idx = chunk["chunk_index"]
            page_num = chunk["page_number"]
            char_count = chunk["character_count"]
            label = f"Chunk #{chunk_idx} · Page {page_num} · {char_count:,} chars"
            with st.expander(label, expanded=(chunk_idx == 0)):
                st.caption(f"Chunk ID: `{chunk['chunk_id']}` · Document ID: `{chunk['document_id'][:12]}…`")
                st.code(chunk["text"], language=None, wrap_lines=True)


def render_recent_documents(compact: bool = True) -> None:
    """Render the uploaded session documents card or an empty state."""
    documents: dict[str, dict[str, Any]] = st.session_state.get("uploaded_documents", {})
    count_badge = (
        _badge_html(f"{len(documents)} uploaded", variant="blue")
        if documents
        else ""
    )
    with st.container(border=True, key=f"dm_card_recent_{'sm' if compact else 'lg'}"):
        _render_html(
            f"""
            <div class="dm-card-header">
            <p class="dm-card-title">Uploaded Documents</p>
            {count_badge}
            </div>
            <p class="dm-card-desc">Validated PDFs held in your current browser session.</p>
            """
        )
        _render_document_list(key_prefix="recent", compact=compact)


def render_getting_started() -> None:
    """Render a concise workflow overview highlighting ready vs. planned stages."""
    with st.container(border=True, key="dm_card_getting_started"):
        _render_html(
            """
            <div class="dm-card-header">
            <p class="dm-card-title">How DocuMind Works</p>
            </div>
            <div class="dm-step-list">
            <div class="dm-step-item">
            <span class="dm-step-num dm-step-num-active">1</span>
            <div class="dm-step-body">
            <div class="dm-step-title-row">
            <span class="dm-step-title">Upload &amp; validate PDFs</span>
            <span class="dm-step-tag dm-step-tag-ready">Active</span>
            </div>
            <div class="dm-step-desc">Verify file integrity, prevent duplicates, and read page counts.</div>
            </div>
            </div>
            <div class="dm-step-item">
            <span class="dm-step-num dm-step-num-active">2</span>
            <div class="dm-step-body">
            <div class="dm-step-title-row">
            <span class="dm-step-title">Extract &amp; chunk text</span>
            <span class="dm-step-tag dm-step-tag-ready">Active</span>
            </div>
            <div class="dm-step-desc">Extract page text and split into overlapping chunks with provenance.</div>
            </div>
            </div>
            <div class="dm-step-item">
            <span class="dm-step-num dm-step-num-planned">3</span>
            <div class="dm-step-body">
            <div class="dm-step-title-row">
            <span class="dm-step-title">Embed &amp; ask with citations</span>
            <span class="dm-step-tag">Planned</span>
            </div>
            <div class="dm-step-desc">Index vectors and answer questions linked to source pages.</div>
            </div>
            </div>
            </div>
            """
        )


def render_chat_workspace() -> None:
    """Render the AI chat workspace with clear user/system visual separation."""
    messages: list[dict[str, str]] = st.session_state["messages"]

    with st.container(border=True, key="dm_card_chat"):
        header_col, action_col = st.columns([3.4, 1.2])
        with header_col:
            badge = _badge_html("Q&A pending backend", variant="amber", dot=True)
            _render_html(
                f"""
                <div class="dm-card-header" style="margin-bottom: 0.45rem;">
                <p class="dm-card-title">Document Conversation</p>
                {badge}
                </div>
                """
            )
        with action_col:
            if messages:
                if st.button(
                    "Clear chat",
                    icon=":material/delete_sweep:",
                    use_container_width=True,
                    key="btn_clear_chat",
                ):
                    st.session_state["messages"] = []
                    st.rerun()

        if not messages:
            examples_markup = ""
            if st.session_state.get("show_examples", True):
                chips = "".join(
                    f'<span class="dm-prompt-chip">{html.escape(p)}</span>'
                    for p in _EXAMPLE_PROMPTS
                )
                examples_markup = (
                    '<div class="dm-prompt-label">'
                    "Example questions (available after integration)"
                    "</div>"
                    f'<div class="dm-prompt-row">{chips}</div>'
                )

            _render_html(
                f"""
                <div class="dm-chat-welcome">
                <div class="dm-chat-welcome-icon">{_LOGO_SVG}</div>
                <p class="dm-chat-welcome-title">Welcome to your document workspace</p>
                <p class="dm-chat-welcome-desc">
                This conversation space is ready for grounded PDF question answering.
                Once the RAG backend and LLM integration are connected, you will be able
                to ask questions and inspect cited passages from your documents.
                </p>
                {examples_markup}
                </div>
                """
            )
        else:
            chat_scroll = st.container(height=320, border=False)
            with chat_scroll:
                for msg in messages:
                    role = msg["role"]
                    with st.chat_message(role):
                        st.markdown(msg["content"])

        prompt = st.chat_input(
            "Ask a question about your document...",
            key="workspace_chat_input",
        )
        if prompt:
            cleaned = prompt.strip()
            if cleaned:
                st.session_state["messages"].append({"role": "user", "content": cleaned})
                st.session_state["messages"].append(
                    {"role": "assistant", "content": _BACKEND_PENDING_NOTICE}
                )
                st.rerun()

        _render_html(
            """
            <div class="dm-chat-notice">
            <span class="dm-dot dm-dot-slate"></span>
            <span>Messages sent now stay in this browser session only. AI responses will activate after backend integration.</span>
            </div>
            """
        )


def render_dashboard() -> None:
    """Render the primary DocuMind workspace dashboard."""
    render_page_header(
        title="Your Documents. Your Intelligence.",
        subtitle="Upload, understand, and interact with your documents using AI.",
        badge_text="Chunking ready · RAG pending",
        badge_variant="blue",
    )

    show_side_panel = st.session_state.get("show_doc_info", True) or st.session_state.get(
        "show_guide", True
    )

    if show_side_panel:
        main_col, side_col = st.columns([1.85, 1.0], gap="large")
    else:
        main_col = st.container()
        side_col = None

    with main_col:
        render_document_upload(key_prefix="workspace")
        render_text_extraction_panel(key_prefix="workspace")
        render_chunking_panel(key_prefix="workspace")
        render_chat_workspace()

    if side_col is not None:
        with side_col:
            if st.session_state.get("show_doc_info", True):
                render_document_info_panel()
            render_recent_documents(compact=True)
            if st.session_state.get("show_guide", True):
                render_getting_started()


def render_documents_view() -> None:
    """Render the dedicated My Documents management view."""
    render_page_header(
        title="My Documents",
        subtitle="Upload, validate, and manage PDFs held in your current session.",
        badge_text="Session memory only",
        badge_variant="neutral",
    )

    render_document_upload(key_prefix="documents")

    documents: dict[str, dict[str, Any]] = st.session_state.get("uploaded_documents", {})
    with st.container(border=True, key="dm_card_doc_library"):
        header_col, action_col = st.columns([3.8, 1.2], vertical_alignment="center")
        with header_col:
            count_badge = (
                _badge_html(
                    f"{len(documents)} document" if len(documents) == 1 else f"{len(documents)} documents",
                    variant="blue",
                )
                if documents
                else ""
            )
            _render_html(
                f"""
                <div class="dm-card-header">
                <p class="dm-card-title">Document Library</p>
                {count_badge}
                </div>
                <p class="dm-card-desc">
                Validated files and cached text extractions remain available across
                reruns in this session only. Persistent storage is not implemented yet.
                </p>
                """
            )
        with action_col:
            if documents and st.button(
                "Remove all",
                icon=":material/delete_sweep:",
                use_container_width=True,
                key="btn_clear_all_docs",
            ):
                _clear_uploaded_documents()
                st.rerun()

        _render_document_list(key_prefix="library", compact=False)

    render_text_extraction_panel(key_prefix="documents")
    render_chunking_panel(key_prefix="documents")


def render_conversations_view() -> None:
    """Render the Recent Conversations view with no fabricated history."""
    render_page_header(
        title="Recent Conversations",
        subtitle="Review saved threads and return to your active document session.",
        badge_text="History not persisted",
        badge_variant="neutral",
    )

    messages: list[dict[str, str]] = st.session_state["messages"]

    with st.container(border=True, key="dm_card_conversations"):
        if messages:
            user_turns = sum(1 for msg in messages if msg["role"] == "user")
            plural = "message" if user_turns == 1 else "messages"
            _render_html(
                f"""
                <div class="dm-session-card">
                <div>
                <div class="dm-session-title">Current session (unsaved)</div>
                <div class="dm-session-meta">
                {user_turns} submitted {plural} &middot; Not persisted to disk or database
                </div>
                </div>
                </div>
                """
            )
            if st.button(
                "Return to Workspace",
                icon=":material/arrow_forward:",
                type="primary",
                key="btn_resume_workspace",
            ):
                st.session_state["active_view"] = VIEW_WORKSPACE
                st.rerun()
            st.divider()

        render_empty_state(
            title="No saved conversations yet",
            description=(
                "Conversation persistence is not enabled yet. Once backend storage and "
                "LLM integration are connected, your past document threads will appear here."
            ),
            icon_svg=_EMPTY_CHAT_SVG,
            large=True,
        )

        if not messages:
            col_l, col_mid, col_r = st.columns([1.4, 1.2, 1.4])
            with col_mid:
                if st.button(
                    "Open Workspace",
                    icon=":material/space_dashboard:",
                    use_container_width=True,
                    type="primary",
                    key="btn_open_workspace_from_conv",
                ):
                    st.session_state["active_view"] = VIEW_WORKSPACE
                    st.rerun()


def render_settings_view() -> None:
    """Render working UI display preferences and read-only backend status."""
    render_page_header(
        title="Settings",
        subtitle="Customize workspace display options and review integration readiness.",
        badge_text="No secrets exposed",
        badge_variant="blue",
    )

    left_col, right_col = st.columns([1.0, 1.0], gap="large")

    with left_col:
        with st.container(border=True, key="dm_card_settings_ui"):
            _render_html(
                """
                <div class="dm-card-header">
                <p class="dm-card-title">Workspace Preferences</p>
                </div>
                <p class="dm-card-desc">
                These controls apply immediately to your current session.
                </p>
                """
            )
            settings_nonce = st.session_state["settings_nonce"]
            st.session_state["show_doc_info"] = st.toggle(
                "Show Document Information panel",
                value=st.session_state["show_doc_info"],
                key=f"toggle_doc_info_{settings_nonce}",
            )
            st.session_state["show_guide"] = st.toggle(
                "Show How DocuMind Works guide",
                value=st.session_state["show_guide"],
                key=f"toggle_guide_{settings_nonce}",
            )
            st.session_state["show_examples"] = st.toggle(
                "Show example questions in empty chat",
                value=st.session_state["show_examples"],
                key=f"toggle_examples_{settings_nonce}",
            )
            st.divider()
            if st.button(
                "Reset session workspace",
                icon=":material/restart_alt:",
                use_container_width=True,
                key="btn_reset_session",
            ):
                _clear_uploaded_documents()
                st.session_state["messages"] = []
                st.session_state["show_doc_info"] = True
                st.session_state["show_guide"] = True
                st.session_state["show_examples"] = True
                st.session_state["settings_nonce"] += 1
                st.toast("Workspace session reset.", icon=":material/check_circle:")
                st.rerun()

    with right_col:
        with st.container(border=True, key="dm_card_settings_status"):
            _render_html(
                """
                <div class="dm-card-header">
                <p class="dm-card-title">Backend Integration Status</p>
                </div>
                <p class="dm-card-desc">
                Read-only overview of planned backend services.
                </p>
                <div class="dm-kv-list">
                <div class="dm-kv-row">
                <span class="dm-kv-label">PDF Upload &amp; Validation (PyMuPDF)</span>
                <span class="dm-badge dm-badge-blue">Active (session)</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">PDF Text Extraction (PyMuPDF)</span>
                <span class="dm-badge dm-badge-blue">Active (session)</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">Document Text Chunking</span>
                <span class="dm-badge dm-badge-blue">Active (session)</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">Embeddings (Sentence Transformers)</span>
                <span class="dm-badge dm-badge-neutral">Not configured</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">Vector Store (ChromaDB)</span>
                <span class="dm-badge dm-badge-neutral">Not configured</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">RAG &amp; LLM (LangChain)</span>
                <span class="dm-badge dm-badge-neutral">Not configured</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">API Keys &amp; Secrets</span>
                <span class="dm-badge dm-badge-blue">Managed via .env</span>
                </div>
                </div>
                <div class="dm-footnote">
                Sensitive credentials are never stored in frontend source code or rendered
                in the user interface. Configure them through a local environment file when
                enabling backend modules.
                </div>
                """
            )


def render_about_view() -> None:
    """Render product overview, planned architecture, and stack information."""
    render_page_header(
        title="About DocuMind",
        subtitle="AI-Powered Document Intelligence for accurate, source-grounded PDF Q&A.",
        badge_text=APP_VERSION,
        badge_variant="neutral",
    )

    with st.container(border=True, key="dm_card_about_overview"):
        _render_html(
            """
            <div class="dm-card-header">
            <p class="dm-card-title">Overview</p>
            </div>
            <p class="dm-card-desc" style="margin-bottom: 0; color: #334155;">
            DocuMind is a Retrieval-Augmented Generation (RAG) workspace designed to help
            users upload PDF documents, extract structured meaning, and ask natural-language
            questions backed by verifiable references to the original text. The current build
            provides the Streamlit frontend interface while the backend modules are prepared
            for integration.
            </p>
            """
        )

    with st.container(border=True, key="dm_card_about_arch"):
        _render_html(
            """
            <div class="dm-card-header">
            <p class="dm-card-title">Planned Architecture</p>
            </div>
            <div class="dm-arch-grid">
            <div class="dm-arch-item">
            <div class="dm-arch-num">01 &middot; INGEST</div>
            <div class="dm-arch-title">Document Processing</div>
            <div class="dm-arch-path">backend/document_processing/</div>
            <div class="dm-arch-desc">Extract PDF text with page metadata and split content into semantic chunks.</div>
            </div>
            <div class="dm-arch-item">
            <div class="dm-arch-num">02 &middot; EMBED</div>
            <div class="dm-arch-title">Embeddings</div>
            <div class="dm-arch-path">backend/embeddings/</div>
            <div class="dm-arch-desc">Generate dense vector representations for chunked document passages.</div>
            </div>
            <div class="dm-arch-item">
            <div class="dm-arch-num">03 &middot; STORE</div>
            <div class="dm-arch-title">Vector Store</div>
            <div class="dm-arch-path">backend/vector_store/</div>
            <div class="dm-arch-desc">Persist and query embeddings locally for fast semantic similarity search.</div>
            </div>
            <div class="dm-arch-item">
            <div class="dm-arch-num">04 &middot; ANSWER</div>
            <div class="dm-arch-title">RAG Pipeline</div>
            <div class="dm-arch-path">backend/rag/</div>
            <div class="dm-arch-desc">Retrieve relevant context and generate grounded answers with citations.</div>
            </div>
            </div>
            """
        )

    with st.container(border=True, key="dm_card_about_stack"):
        chips = "".join(
            f'<span class="dm-tech-chip">{html.escape(item)}</span>'
            for item in _TECH_STACK
        )
        _render_html(
            f"""
            <div class="dm-card-header">
            <p class="dm-card-title">Technology Stack</p>
            </div>
            <div class="dm-tech-row">{chips}</div>
            <div class="dm-footnote">
            <strong>Version:</strong> {html.escape(APP_VERSION)} &nbsp;&middot;&nbsp;
            <strong>Status:</strong> {html.escape(APP_STATUS)} &nbsp;&middot;&nbsp;
            <strong>License:</strong> MIT License (&copy; 2026 Dhanyashree S)
            </div>
            """
        )

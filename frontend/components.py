"""Reusable UI components and page views for the DocuMind Streamlit frontend."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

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


def _format_file_size(size_bytes: int) -> str:
    """Format a byte count into a human-readable size label."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.2f} MB"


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
        "staged_document": None,
        "show_doc_info": True,
        "show_guide": True,
        "show_examples": True,
        "uploader_nonce": 0,
        "settings_nonce": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _clear_staged_document() -> None:
    """Clear staged PDF metadata and reset the file uploader widget."""
    st.session_state["staged_document"] = None
    st.session_state["uploader_nonce"] += 1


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
    """Render the PDF upload section without performing backend processing."""
    with st.container(border=True, key=f"dm_card_upload_{key_prefix}"):
        badge = _badge_html("PDF only", variant="blue")
        _render_html(
            f"""
            <div class="dm-card-header">
            <p class="dm-card-title">Upload Document</p>
            {badge}
            </div>
            <p class="dm-card-desc">
            Select a PDF file to stage it in the workspace. Text extraction, chunking,
            and indexing will run automatically once the backend pipeline is connected.
            </p>
            """
        )

        uploader_key = f"pdf_uploader_{key_prefix}_{st.session_state['uploader_nonce']}"
        uploaded_file = st.file_uploader(
            "Upload a PDF document",
            type=["pdf"],
            accept_multiple_files=False,
            label_visibility="collapsed",
            key=uploader_key,
        )

        # Store only lightweight browser-reported metadata. Do not parse or save bytes.
        if uploaded_file is not None:
            st.session_state["staged_document"] = {
                "name": uploaded_file.name,
                "type": uploaded_file.type or "application/pdf",
                "size_bytes": int(uploaded_file.size),
            }

        staged = st.session_state.get("staged_document")
        if staged is not None:
            safe_name = html.escape(staged["name"])
            safe_size = html.escape(_format_file_size(staged["size_bytes"]))
            _render_html(
                f"""
                <div class="dm-staged-bar">
                <span>
                <strong>Staged (not processed):</strong> {safe_name} ({safe_size}).
                PDF parsing and vector indexing are pending backend integration, so this
                file is not saved to disk or analyzed yet.
                </span>
                </div>
                """
            )
            col_spacer, col_clear = st.columns([3.5, 1.2])
            with col_clear:
                if st.button(
                    "Remove file",
                    icon=":material/close:",
                    use_container_width=True,
                    key=f"clear_doc_{key_prefix}",
                ):
                    _clear_staged_document()
                    st.rerun()

        _render_html(
            """
            <div class="dm-meta-strip">
            <span><strong>Supported format:</strong> PDF (.pdf)</span>
            <span><strong>Mode:</strong> Single document preview</span>
            <span><strong>Pipeline:</strong> Awaiting integration</span>
            </div>
            """
        )


def render_document_info_panel() -> None:
    """Render document metadata fields with honest empty or staged states."""
    staged = st.session_state.get("staged_document")

    with st.container(border=True, key="dm_card_doc_info"):
        if staged is None:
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
                <span class="dm-kv-value dm-kv-empty">None selected</span>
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
                Metadata and page counts will populate automatically once PDF processing
                is integrated.
                </div>
                """
            )
        else:
            safe_name = html.escape(staged["name"])
            safe_type = html.escape("PDF (.pdf)")
            safe_size = html.escape(_format_file_size(staged["size_bytes"]))
            status_badge = _badge_html("Pending backend", variant="amber", dot=True)
            _render_html(
                f"""
                <div class="dm-card-header">
                <p class="dm-card-title">Document Information</p>
                {status_badge}
                </div>
                <div class="dm-kv-list">
                <div class="dm-kv-row">
                <span class="dm-kv-label">Document name</span>
                <span class="dm-kv-value" title="{safe_name}">{safe_name}</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">File type</span>
                <span class="dm-kv-value">{safe_type}</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">File size</span>
                <span class="dm-kv-value">{safe_size}</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">Number of pages</span>
                <span class="dm-kv-value dm-kv-empty">Not processed</span>
                </div>
                <div class="dm-kv-row">
                <span class="dm-kv-label">Processing status</span>
                <span class="dm-kv-value">Awaiting pipeline</span>
                </div>
                </div>
                <div class="dm-footnote">
                Only browser-reported file details are shown. Page extraction is not
                implemented yet.
                </div>
                """
            )


def render_recent_documents(compact: bool = True) -> None:
    """Render the recent documents section with an authentic empty state."""
    with st.container(border=True, key=f"dm_card_recent_{'sm' if compact else 'lg'}"):
        _render_html(
            """
            <div class="dm-card-header">
            <p class="dm-card-title">Recent Documents</p>
            </div>
            <p class="dm-card-desc">Processed PDFs will appear here once storage is enabled.</p>
            """
        )
        render_empty_state(
            title="No documents yet",
            description=(
                "Your workspace has no processed documents. Uploaded files will be listed "
                "here after backend extraction and indexing are integrated."
            ),
            icon_svg=_EMPTY_DOC_SVG,
            large=not compact,
        )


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
            <span class="dm-step-title">Upload a PDF</span>
            <span class="dm-step-tag dm-step-tag-ready">UI ready</span>
            </div>
            <div class="dm-step-desc">Stage a document directly in the workspace.</div>
            </div>
            </div>
            <div class="dm-step-item">
            <span class="dm-step-num dm-step-num-planned">2</span>
            <div class="dm-step-body">
            <div class="dm-step-title-row">
            <span class="dm-step-title">Extract &amp; index</span>
            <span class="dm-step-tag">Planned</span>
            </div>
            <div class="dm-step-desc">Chunk text, generate embeddings, and store vectors.</div>
            </div>
            </div>
            <div class="dm-step-item">
            <span class="dm-step-num dm-step-num-planned">3</span>
            <div class="dm-step-body">
            <div class="dm-step-title-row">
            <span class="dm-step-title">Ask with citations</span>
            <span class="dm-step-tag">Planned</span>
            </div>
            <div class="dm-step-desc">Receive grounded answers linked to source pages.</div>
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
        badge_text="Frontend ready · Backend pending",
        badge_variant="amber",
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
        subtitle="Stage PDFs for preview and monitor document processing readiness.",
        badge_text="Storage not connected",
        badge_variant="neutral",
    )

    render_document_upload(key_prefix="documents")

    staged = st.session_state.get("staged_document")
    with st.container(border=True, key="dm_card_doc_library"):
        _render_html(
            """
            <div class="dm-card-header">
            <p class="dm-card-title">Document Library</p>
            </div>
            <p class="dm-card-desc">
            Persistent document storage and indexing are not implemented yet.
            </p>
            """
        )
        if staged is None:
            render_empty_state(
                title="Your document library is empty",
                description=(
                    "No processed documents are available. Once backend extraction and "
                    "vector storage are connected, uploaded PDFs will appear here with "
                    "page counts and indexing status."
                ),
                icon_svg=_EMPTY_DOC_SVG,
                large=True,
            )
        else:
            safe_name = html.escape(staged["name"])
            safe_size = html.escape(_format_file_size(staged["size_bytes"]))
            status_pill = _badge_html("Pending backend", variant="amber", dot=True)
            _render_html(
                f"""
                <div class="dm-doc-row dm-doc-row-head">
                <span>Document</span>
                <span>Type</span>
                <span>Size</span>
                <span>Pages</span>
                <span>Status</span>
                </div>
                <div class="dm-doc-row dm-doc-row-body">
                <span class="dm-doc-name" title="{safe_name}">{safe_name}</span>
                <span>PDF</span>
                <span>{safe_size}</span>
                <span class="dm-kv-empty">Not processed</span>
                <span>{status_pill}</span>
                </div>
                <div class="dm-footnote">
                This file is only staged in the current browser session and has not been
                saved, parsed, or indexed.
                </div>
                """
            )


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
                _clear_staged_document()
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
                <span class="dm-kv-label">PDF Extraction (PyMuPDF)</span>
                <span class="dm-badge dm-badge-neutral">Not connected</span>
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

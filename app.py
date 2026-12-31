"""DocuMind AI: entry point for the Streamlit web application."""

from __future__ import annotations

import streamlit as st

from frontend import APP_NAME
from frontend.components import (
    VIEW_ABOUT,
    VIEW_CONVERSATIONS,
    VIEW_DOCUMENTS,
    VIEW_SETTINGS,
    VIEW_WORKSPACE,
    init_session_state,
    render_about_view,
    render_conversations_view,
    render_dashboard,
    render_documents_view,
    render_settings_view,
    render_sidebar,
)
from frontend.styles import apply_custom_styles

# Page settings must be the first Streamlit command.
st.set_page_config(
    page_title=f"{APP_NAME} — AI-Powered Document Intelligence",
    page_icon=":material/description:",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    """Initialize application state, apply styling, and route the active view."""
    init_session_state()
    apply_custom_styles()

    active_view = render_sidebar()

    routes = {
        VIEW_WORKSPACE: render_dashboard,
        VIEW_DOCUMENTS: render_documents_view,
        VIEW_CONVERSATIONS: render_conversations_view,
        VIEW_SETTINGS: render_settings_view,
        VIEW_ABOUT: render_about_view,
    }
    routes.get(active_view, render_dashboard)()


if __name__ == "__main__":
    main()

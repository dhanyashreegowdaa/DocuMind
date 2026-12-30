"""DocuMind AI: entry point for the Streamlit application."""

import streamlit as st

# Page settings. This must be the first Streamlit command in the script.
st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📄",
    layout="wide",
)

st.title("📄 DocuMind AI")
st.subheader("AI-Powered Document Intelligence")

st.write(
    "DocuMind is being built to help you work with PDF documents: "
    "upload a file, ask questions about it, and receive AI-generated "
    "answers with references to the source text."
)

st.info(
    "Welcome! This is the initial development stage. "
    "Document upload and AI features are not available yet."
)

st.divider()
st.caption("DocuMind AI | Built with Python and Streamlit")

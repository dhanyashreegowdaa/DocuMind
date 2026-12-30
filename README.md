# DocuMind: AI-Powered Document Intelligence

**Day 1 starter project.** This repository contains the initial Streamlit landing page and the planned folder structure for a document question-answering application. PDF processing, embeddings, vector storage, and RAG are not implemented yet.

## Run locally

Use Python 3.10 or newer. From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app opens at <http://localhost:8501>.

## Planned project structure

- `frontend/` — user interface components
- `backend/document_processing/` — PDF extraction and text chunking
- `backend/embeddings/` — text embedding generation
- `backend/vector_store/` — vector database integration
- `backend/rag/` — retrieval and answer generation
- `tests/` — automated tests
- `data/` — local uploads and generated data (ignored by Git)

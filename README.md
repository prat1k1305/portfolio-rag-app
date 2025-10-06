# Portfolio RAG App (Backend)

Backend service for the Portfolio RAG application:
- Ingests PDF resumes from `DATA_DIR`
- Creates embeddings and stores vectors in Chroma DB
- Exposes FastAPI endpoints for ingestion and querying
- Template adapter to call Google Gemini (Vertex AI)

See `.env.example` for configuration.

Quick start:
1. Copy your resumes into `data/documents/`
2. Copy `.env.example` -> `.env` and set `API_KEY`
3. `docker-compose up --build`
4. POST `/ingest` with header `x-api-key: <API_KEY>`
5. POST `/query` with header `x-api-key` and JSON `{"question": "...","top_k":4}`

Security: change `API_KEY` and secure your Vertex AI credentials if used.

# app/server/ingestion/ingest.py
from pathlib import Path
from app.server.ingestion.parsers import parse_pdf_to_text
from app.server.utils.chunker import chunk_text
from app.server.embeddings.embedder import LocalEmbedder
from app.server.vectorstore.store import ChromaStore


def ingest_folder(folder_path: str = None, persist_dir: str = None):
    folder = Path(folder_path)
    persist_dir = persist_dir
    embedder = LocalEmbedder()
    store = ChromaStore(persist_directory=persist_dir, collection_name="resume_collection")

    pdf_files = list(folder.glob("*.pdf")) + list(folder.glob("*.PDF"))
    chunks_total = 0
    for pdf in pdf_files:
        text = parse_pdf_to_text(pdf)
        if not text.strip():
            continue
        chunks = chunk_text(text)
        texts = [c["text"] for c in chunks]
        ids = [f"{pdf.name}::{c['id']}" for c in chunks]
        metadatas = [{"source": pdf.name, "start": c["start"], "end": c["end"]} for c in chunks]
        embeddings = embedder.embed_texts(texts)
        store.add_documents(ids=ids, documents=texts, metadatas=metadatas, embeddings=embeddings)
        chunks_total += len(chunks)
    return {"files_indexed": len(pdf_files), "chunks_added": chunks_total, "chroma_persist_dir": persist_dir}

# app/server/rag/retriever.py
from app.server.embeddings.embedder import LocalEmbedder
from app.server.vectorstore.store import ChromaStore
from typing import List

class Retriever:
    def __init__(self, persist_dir: str = None, collection_name: str = "resume_collection"):
        from app.server.config import CHROMA_PERSIST_DIR
        self.embedder = LocalEmbedder()
        self.store = ChromaStore(persist_directory=str(persist_dir or CHROMA_PERSIST_DIR), collection_name=collection_name)

    def retrieve(self, query: str, top_k: int = 5):
        q_emb = self.embedder.embed_query(query)
        return self.store.query(q_emb, top_k=top_k)

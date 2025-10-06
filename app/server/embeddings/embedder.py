# app/server/embeddings/embedder.py
from sentence_transformers import SentenceTransformer
from typing import List
class LocalEmbedder:
    def __init__(self, model_name: str = None):
        self.model_name = model_name
        self.model = SentenceTransformer(self.model_name)

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        arr = self.model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        return [a.tolist() for a in arr]

    def embed_query(self, text: str) -> List[float]:
        arr = self.model.encode([text], convert_to_numpy=True)[0]
        return arr.tolist()
embedder = LocalEmbedder(model_name='Qwen/Qwen3-Embedding-0.6B')
# app/server/vectorstore/store.py
from app.server.vectorstore.chroma_client import get_chroma_client
from pathlib import Path
from typing import List

class ChromaStore:
    def __init__(self,collection_name: str = "resume_collection"):
        self.client = get_chroma_client()
        self.collection_name = collection_name
        try:
            self.collection = self.client.get_collection(name=self.collection_name)
        except Exception:
            self.collection = self.client.create_collection(name=self.collection_name)

    def add_documents(self, ids: List[str], documents: List[str], metadatas: List[dict], embeddings: List[List[float]]):
        self.collection.add(documents=documents, metadatas=metadatas, ids=ids, embeddings=embeddings)

    def query(self, embedding: List[float], top_k: int = 5):
        results = self.collection.query(query_embeddings=[embedding], n_results=top_k, include=["documents","metadatas","distances"])
        out = []
        for i in range(len(results["ids"][0])):
            out.append({
                "id": results["ids"][0][i],
                "document": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]
            })
        return out

    def count(self):
        return self.collection.count()

    def add_user(self, user_id: str, user_metadata: dict):
        # Store user info as a document in 'users' collection, no embedding
        users_collection = self.client.get_or_create_collection(name="users")
        users_collection.add(documents=[user_id], metadatas=[user_metadata], ids=[user_id])

    def get_user(self, user_id: str):
        users_collection = self.client.get_or_create_collection(name="users")
        results = users_collection.get(ids=[user_id], include=["documents", "metadatas"])
        if results["ids"]:
            return results["metadatas"][0]
        return None

    def list_users(self):
        users_collection = self.client.get_or_create_collection(name="users")
        results = users_collection.get(include=["documents", "metadatas"])
        return results["metadatas"]

    def update_user(self, user_id: str, updates: dict):
        users_collection = self.client.get_or_create_collection(name="users")
        user = self.get_user(user_id)
        if not user:
            raise Exception("User not found")
        user.update(updates)
        users_collection.update(ids=[user_id], metadatas=[user])

    def delete_user(self, user_id: str):
        users_collection = self.client.get_or_create_collection(name="users")
        users_collection.delete(ids=[user_id])

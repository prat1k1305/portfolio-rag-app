# app/server/vectorstore/schema.py
# Simple schemas / types for stored metadata (optional)
from pydantic import BaseModel

class ChunkMeta(BaseModel):
    source: str
    start: int
    end: int
    extra: dict = {}

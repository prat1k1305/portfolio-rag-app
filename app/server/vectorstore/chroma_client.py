import os
from chromadb import Client, PersistentClient
from pathlib import Path
try:
    from chromadb import HttpClient
except ImportError:
    HttpClient = None
from chromadb.config import Settings

def get_chroma_client():
    """
    Returns a ChromaDB client instance based on environment variables.
    Modes:
      - local: in-memory
      - persistent: local persistent
      - remote: HTTP client to server
    """
    mode = os.getenv("CHROMA_MODE", "local").lower()
    if mode == "remote":
        if HttpClient is None:
            raise ImportError("chromadb.HttpClient not available in this version.")
        host = os.getenv("CHROMA_HOST", "localhost")
        port = int(os.getenv("CHROMA_PORT", "8000"))
        return HttpClient(host=host, port=port)
    elif mode == "persistent":
        persist_dir = Path(__file__).parent.parent / "chromadb"
        persist_dir.mkdir(parents=True, exist_ok=True)
        return PersistentClient(path=persist_dir)
    else:
        # Default: local in-memory
        return Client(Settings())


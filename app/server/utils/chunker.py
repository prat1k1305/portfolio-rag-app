# app/server/utils/chunker.py
def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100):
    """
    Token-approximate chunker (character-based).
    Returns list of dicts with id, text, start, end.
    """
    chunks = []
    n = len(text)
    start = 0
    idx = 0
    while start < n:
        end = min(start + chunk_size, n)
        piece = text[start:end].strip()
        if piece:
            chunks.append({"id": f"chunk_{idx}", "text": piece, "start": start, "end": end})
            idx += 1
        start += chunk_size - overlap
    return chunks

def test_chunker_basic():
    from app.server.utils.chunker import chunk_text
    t = "a" * 1200
    chunks = chunk_text(t, chunk_size=500, overlap=100)
    assert len(chunks) >= 2

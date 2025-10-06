def test_retriever_import():
    from app.server.rag.retriever import Retriever
    r = Retriever()
    assert r is not None

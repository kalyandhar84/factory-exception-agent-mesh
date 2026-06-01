from factory_mesh.rag import search


def test_rag_returns_hits():
    hits = search("scrap spike containment supplier lot", limit=2)
    assert hits
    assert hits[0].score > 0

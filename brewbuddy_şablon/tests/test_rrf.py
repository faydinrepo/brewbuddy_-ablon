import pytest
from langchain_core.documents import Document
from app.services.hybrid_retriever import ReciprocalRankFusionRetriever

class MockRetriever:
    def __init__(self, docs):
        self.docs = docs

    def invoke(self, query: str):
        return self.docs

    async def ainvoke(self, query: str, config=None):
        return self.docs

def test_rrf_fusion_ranking():
    doc1 = Document(page_content="E01 hatası su haznesi boş demektir.", metadata={"id": 1, "kaynak": "kilavuz"})
    doc2 = Document(page_content="EP5547/90 LatteGo kahve makinesi.", metadata={"id": 2, "kaynak": "urun"})
    doc3 = Document(page_content="Kullanıcılar süt köpürtücüden çok memnun.", metadata={"id": 3, "kaynak": "yorumlar"})

    # Vector retriever returns [doc1, doc2]
    # BM25 retriever returns [doc2, doc3]
    vec_retriever = MockRetriever([doc1, doc2])
    bm25_retriever = MockRetriever([doc2, doc3])

    rrf = ReciprocalRankFusionRetriever(
        vector_retriever=vec_retriever,
        bm25_retriever=bm25_retriever,
        top_k=2,
        k_const=60
    )

    results = rrf.invoke("kahve makinesi E01 hatası")

    assert len(results) <= 2
    # doc2 appeared in both retrievers, so it should rank first or doc1/doc2 at top
    contents = [d.page_content for d in results]
    assert doc2.page_content in contents

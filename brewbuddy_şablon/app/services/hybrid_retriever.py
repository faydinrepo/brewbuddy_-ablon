import os
import asyncio
from pathlib import Path
from typing import List, Optional
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_community.retrievers.bm25 import BM25Retriever
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

DATA_DIR = Path(__file__).parent.parent.parent / "data"

def load_all_documents() -> List[Document]:
    """
    data/ dizinindeki ve yüklenen tüm .md, .txt, .pdf belgelerini okur,
    metin parçalarına böler ve kaynak etiketlerini ekler.
    """
    docs = []
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

    if not DATA_DIR.exists():
        return docs

    for file_path in DATA_DIR.glob("*"):
        if file_path.suffix.lower() in [".md", ".txt"]:
            try:
                content = file_path.read_text(encoding="utf-8")
                kaynak = file_path.stem.lower()
                split_docs = splitter.create_documents(
                    texts=[content],
                    metadatas=[{"kaynak": kaynak, "dosya": file_path.name}]
                )
                docs.extend(split_docs)
            except Exception as e:
                print(f"Hata ({file_path.name}): {e}")

        elif file_path.suffix.lower() == ".pdf":
            try:
                reader = PdfReader(str(file_path))
                text = ""
                for page in reader.pages:
                    text += (page.extract_text() or "") + "\n"
                kaynak = file_path.stem.lower()
                split_docs = splitter.create_documents(
                    texts=[text],
                    metadatas=[{"kaynak": kaynak, "dosya": file_path.name}]
                )
                docs.extend(split_docs)
            except Exception as e:
                print(f"Hata PDF ({file_path.name}): {e}")

    return docs

class ReciprocalRankFusionRetriever(BaseRetriever):
    """
    BM25 (Anahtar Kelime Araması) ve PGVector (Semantik Arama) sonuçlarını
    Reciprocal Rank Fusion (RRF) algoritması ile harmanlayan hibrit arayıcı.
    """
    vector_retriever: BaseRetriever
    bm25_retriever: BM25Retriever
    top_k: int = 4
    kaynak_filter: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True

    def _get_relevant_documents(self, query: str) -> List[Document]:
        return asyncio.run(self._aget_relevant_documents(query))

    async def _aget_relevant_documents(self, query: str) -> List[Document]:
        # 1. Semantik arama ve BM25 aramasını paralel çağırıyoruz
        try:
            vector_task = self.vector_retriever.ainvoke(query)
        except Exception:
            vector_task = asyncio.to_thread(self.vector_retriever.get_relevant_documents, query)

        try:
            bm25_task = asyncio.to_thread(self.bm25_retriever.get_relevant_documents, query)
        except Exception:
            bm25_task = asyncio.to_thread(self.bm25_retriever.invoke, query)

        vector_docs, bm25_docs = await asyncio.gather(vector_task, bm25_task)

        # 2. Filtre varsa metadata süzgecinden geçir
        if self.kaynak_filter:
            f = self.kaynak_filter.lower()
            vector_docs = [d for d in vector_docs if d.metadata.get("kaynak", "").lower() == f]
            bm25_docs = [d for d in bm25_docs if d.metadata.get("kaynak", "").lower() == f]

        # 3. Reciprocal Rank Fusion (RRF) Hesabı (k=60)
        scores = {}
        
        for rank, doc in enumerate(bm25_docs):
            key = (doc.page_content, doc.metadata.get("kaynak", ""))
            current_score = scores.get(key, (0.0, doc))[0]
            scores[key] = (current_score + 1.0 / (60 + rank + 1), doc)

        for rank, doc in enumerate(vector_docs):
            key = (doc.page_content, doc.metadata.get("kaynak", ""))
            current_score = scores.get(key, (0.0, doc))[0]
            scores[key] = (current_score + 1.0 / (60 + rank + 1), doc)

        # 4. RRF skorlarına göre azalan sırada sırala ve top_k tane döndür
        sorted_items = sorted(scores.values(), key=lambda x: x[0], reverse=True)
        return [doc for score, doc in sorted_items[:self.top_k]]

_bm25_instance: Optional[BM25Retriever] = None

def get_bm25_retriever(force_reload: bool = False) -> BM25Retriever:
    global _bm25_instance
    if _bm25_instance is None or force_reload:
        docs = load_all_documents()
        if docs:
            _bm25_instance = BM25Retriever.from_documents(docs, k=10)
        else:
            _bm25_instance = BM25Retriever.from_texts(["BrewBuddy kahve makinesi asistanı."], k=1)
    return _bm25_instance

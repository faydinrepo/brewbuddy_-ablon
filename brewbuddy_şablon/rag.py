"""Tek parça — BrewBuddy destek asistanı: tek LCEL RAG chain. TASKS.md T1'e bak.
data/ altındaki TÜM .md dosyaları bilgi tabanı (kılavuz + sipariş + garanti).
Agent/tool YOK — sadece retriever | prompt | model | parser."""
from functools import lru_cache
from pathlib import Path

from config import LLM_MODEL, EMBED_MODEL
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

DATA_DIR = Path(__file__).parent / "data"


@lru_cache(maxsize=1)
def _build_chain():
    """Chain'i tek sefer kur (embed API'sine bir kez gider). Why: import anında değil,
    ilk answer() çağrısında kurulur — key/internet yoksa import patlamaz."""
    docs = []
    for f in DATA_DIR.glob("*.md"):
        docs.extend(TextLoader(str(f), encoding="utf-8").load())

    parcalar = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50).split_documents(docs)
    store = FAISS.from_documents(parcalar, GoogleGenerativeAIEmbeddings(model=EMBED_MODEL))

    prompt = ChatPromptTemplate.from_template(
        "Sadece aşağıdaki bağlamı kullan. Bağlamda yoksa 'bu bilgi elimde yok' de. "
        "Bağlam: {context} — Soru: {question}"
    )
    model = ChatGoogleGenerativeAI(model=LLM_MODEL)

    return (
        {"context": store.as_retriever(), "question": RunnablePassthrough()}
        | prompt
        | model
        | StrOutputParser()
    )


def answer(soru):
    return _build_chain().invoke(soru)


if __name__ == "__main__":
    # verify: bu çıktıları elle kontrol et
    print(answer("E01 hatası ne demek?"))          # -> su haznesi boş
    print(answer("A123 siparişim nerede?"))         # -> kargoda
    print(answer("SN-1002 garantim geçerli mi?"))   # -> süresi dolmuş
    print(answer("Bitcoin fiyatı kaç?"))            # -> bu bilgi elimde yok

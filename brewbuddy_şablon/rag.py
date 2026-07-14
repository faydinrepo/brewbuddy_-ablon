"""Tek parça — BrewBuddy destek asistanı: tek LCEL RAG chain. docs/tasks/task1.md T1'e bak.
data/ altındaki TÜM .md dosyaları bilgi tabanı (kılavuz + sipariş + garanti).
Agent/tool YOK — sadece retriever | prompt | model | parser."""
from functools import lru_cache
from operator import itemgetter
from pathlib import Path
import tempfile
import shutil
import os
from config import LLM_MODEL, EMBED_MODEL
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# Veri klasörünün mutlak yolu (scriptin yanı — çalışılan dizinden bağımsız)
DATA_DIR = Path(__file__).parent / "data"
INDEX_DIR = Path(__file__).parent / "index"

PROMPT = ChatPromptTemplate.from_template(
    "Sadece aşağıdaki bağlamı kullan. Bağlamda yoksa 'bu bilgi elimde yok' de. "
    "Konuşma Geçmişi:\n{gecmis}\n"
    "Bağlam: {context} — Soru: {question}"
)


def safe_save_faiss(store, index_dir):
    """
    FAISS indeksini Windows'taki Türkçe karakterli klasör yolu sorunundan
    kaçınmak için önce geçici bir ASCII klasöre yazar, ardından asıl hedefe kopyalar.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        store.save_local(str(temp_path))
        if index_dir.exists():
            shutil.rmtree(index_dir)
        shutil.copytree(str(temp_path), str(index_dir))


def safe_load_faiss(index_dir, embeddings):
    """
    FAISS indeksini geçici bir ASCII klasöre kopyalayarak güvenli bir şekilde yükler.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        # index klasöründeki dosyaları geçici klasöre kopyalayalım
        for f in index_dir.glob("*"):
            shutil.copy(f, temp_path)
        return FAISS.load_local(str(temp_path), embeddings, allow_dangerous_deserialization=True)


@lru_cache(maxsize=1)
def _chain():
    """RAG zincirini ilk çağrıda bir kez kur (lazy, tek sefer)."""
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL)
    
    if INDEX_DIR.exists():
        print("Kalıcı FAISS indeksi diskten yükleniyor...")
        store = safe_load_faiss(INDEX_DIR, embeddings)
    else:
        print("İndeks bulunamadı. data/ altındaki belgelerden yeni indeks oluşturuluyor...")
        docs = []
        for f in DATA_DIR.glob("*.md"):
            docs.extend(TextLoader(str(f), encoding="utf-8").load())
        parcalar = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50).split_documents(docs)
        store = FAISS.from_documents(parcalar, embeddings)
        print("Yeni indeks diske kaydediliyor...")
        safe_save_faiss(store, INDEX_DIR)
        
    model = ChatGoogleGenerativeAI(model=LLM_MODEL)
    return (
        {
            "context": itemgetter("question") | store.as_retriever(),
            "question": itemgetter("question"),
            "gecmis": itemgetter("gecmis")
        }
        | PROMPT
        | model
        | StrOutputParser()
    )


def format_gecmis(gecmis):
    if not gecmis:
        return ""
    lines = []
    for s, c in gecmis:
        lines.append(f"Kullanıcı: {s}")
        lines.append(f"Asistan: {c}")
    return "\n".join(lines)


def answer(soru, gecmis=None):
    gecmis_str = format_gecmis(gecmis)
    return _chain().invoke({"question": soru, "gecmis": gecmis_str})


if __name__ == "__main__":
    # verify: bu çıktıları elle kontrol et
    print(answer("E01 hatası ne demek?"))          # -> su haznesi boş
    print(answer("A123 siparişim nerede?"))         # -> kargoda
    print(answer("SN-1002 garantim geçerli mi?"))   # -> süresi dolmuş
    print(answer("Bitcoin fiyatı kaç?"))            # -> bu bilgi elimde yok


from functools import lru_cache
from operator import itemgetter
from pathlib import Path
import tempfile
import shutil
import os
from config import LLM_MODEL, EMBED_MODEL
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
def get_vector_store():
    """
    FAISS indeksini diskten yükleyip hafızada cache'ler.
    Bu sayede her sorguda diske gitme maliyeti engellenir.
    """
    if not INDEX_DIR.exists():
        raise RuntimeError("index yok — önce: python ingest.py")
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL)
    print("Kalıcı FAISS indeksi diskten yükleniyor...")
    return safe_load_faiss(INDEX_DIR, embeddings)


def format_gecmis(gecmis):
    if not gecmis:
        return ""
    lines = []
    for s, c in gecmis:
        lines.append(f"Kullanıcı: {s}")
        lines.append(f"Asistan: {c}")
    return "\n".join(lines)


def answer(soru, gecmis=None, kaynak=None):
    """
    Soruyu RAG zincirine besleyerek yanıtlar. 
    Gerektiğinde 'kaynak' filtresi uygular.
    """
    gecmis_str = format_gecmis(gecmis)
    store = get_vector_store()
    
    # Eğer kaynak filtresi belirtilmişse search_kwargs içine ekliyoruz
    search_kwargs = {}
    if kaynak:
        search_kwargs["filter"] = {"kaynak": kaynak}
        
    retriever = store.as_retriever(search_kwargs=search_kwargs)
    model = ChatGoogleGenerativeAI(model=LLM_MODEL)
    
    chain = (
        {
            "context": itemgetter("question") | retriever,
            "question": itemgetter("question"),
            "gecmis": itemgetter("gecmis")
        }
        | PROMPT
        | model
        | StrOutputParser()
    )
    return chain.invoke({"question": soru, "gecmis": gecmis_str})


if __name__ == "__main__":
    # verify: bu çıktıları elle kontrol et
    print(answer("E01 hatası ne demek?"))          # -> su haznesi boş
    print(answer("A123 siparişim nerede?"))         # -> kargoda
    print(answer("SN-1002 garantim geçerli mi?"))   # -> süresi dolmuş
    print(answer("Bitcoin fiyatı kaç?"))            # -> bu bilgi elimde yok


"""Tek parça — BrewBuddy destek asistanı: tek LCEL RAG chain. docs/tasks/task1.md T1'e bak.
data/ altındaki TÜM .md dosyaları bilgi tabanı (kılavuz + sipariş + garanti).
Agent/tool YOK — sadece retriever | prompt | model | parser."""
from functools import lru_cache
from operator import itemgetter
from pathlib import Path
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

PROMPT = ChatPromptTemplate.from_template(
    "Sadece aşağıdaki bağlamı kullan. Bağlamda yoksa 'bu bilgi elimde yok' de. "
    "Konuşma Geçmişi:\n{gecmis}\n"
    "Bağlam: {context} — Soru: {question}"
)


@lru_cache(maxsize=1)
def _chain():
    """RAG zincirini ilk çağrıda bir kez kur (lazy, tek sefer).
    Why: modül import anında kurmak → her `import rag`'da (CLI açılışı, her uvicorn
    worker/reload) tüm chunk'ları yeniden embed'ler = paralı API + yavaş açılış;
    key/internet yoksa import bile patlar. lru_cache(1) → süreç başına tek kurulum."""
    docs = []
    for f in DATA_DIR.glob("*.md"):
        docs.extend(TextLoader(str(f), encoding="utf-8").load())
    parcalar = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50).split_documents(docs)
    store = FAISS.from_documents(parcalar, GoogleGenerativeAIEmbeddings(model=EMBED_MODEL))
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


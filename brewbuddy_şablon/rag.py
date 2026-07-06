"""Tek parça — BrewBuddy destek asistanı: tek LCEL RAG chain. TASKS.md T1'e bak.
data/ altındaki TÜM .md dosyaları bilgi tabanı (kılavuz + sipariş + garanti).
Agent/tool YOK — sadece retriever | prompt | model | parser."""
import shutil
import tempfile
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
INDEX_DIR = Path(__file__).parent / "faiss_index"


_FILES = ("index.faiss", "index.pkl")


def _via_ascii_tmp(unicode_dir, work):
    """faiss'in C okuyucu/yazıcısı non-ASCII path açamıyor (klasörde 'ş' var).
    Why: işi ASCII temp klasörde yaptır, dosyaları Python (unicode-safe) ile taşı.
    ponytail: %TEMP% ASCII varsayılıyor; kullanıcı adında Türkçe harf varsa burası da kırılır."""
    with tempfile.TemporaryDirectory() as tmp:
        return work(Path(tmp))


def _build_store(embeddings):
    """FAISS'i diskten yükle; yoksa data/'dan kur ve diske kaydet (persistent).
    Why allow_dangerous: index'i biz üretip repoya koyuyoruz, güvenilir kaynak.
    ponytail: data/*.md değişince index bayatlar — yeniden indekslemek için faiss_index/'i sil."""
    if INDEX_DIR.exists():
        def load(tmp):
            for name in _FILES:
                shutil.copyfile(INDEX_DIR / name, tmp / name)
            return FAISS.load_local(str(tmp), embeddings, allow_dangerous_deserialization=True)
        return _via_ascii_tmp(INDEX_DIR, load)

    docs = []
    for f in DATA_DIR.glob("*.md"):
        docs.extend(TextLoader(str(f), encoding="utf-8").load())
    parcalar = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50).split_documents(docs)
    store = FAISS.from_documents(parcalar, embeddings)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    def save(tmp):
        store.save_local(str(tmp))
        for name in _FILES:
            shutil.copyfile(tmp / name, INDEX_DIR / name)
    _via_ascii_tmp(INDEX_DIR, save)
    return store


@lru_cache(maxsize=1)
def _build_chain():
    """Chain'i tek sefer kur. Why: import anında değil, ilk answer() çağrısında
    kurulur — key/internet yoksa import patlamaz."""
    store = _build_store(GoogleGenerativeAIEmbeddings(model=EMBED_MODEL))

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

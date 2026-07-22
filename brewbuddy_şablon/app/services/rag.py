import asyncio
from operator import itemgetter
from pathlib import Path
import tempfile
import shutil
import os
from app.core.config import settings
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel

# Veri klasörünün mutlak yolu (scriptin yanı — çalışılan dizinden bağımsız)
DATA_DIR = Path(__file__).parent.parent.parent / "data"
INDEX_DIR = Path(__file__).parent.parent.parent / "index"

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


# get_vector_store kaldırıldı. FAISS indeksi lifespan ile yüklenecektir.


def format_docs(docs):
    """Doküman listesini tek bir metin halinde birleştirir."""
    return "\n\n".join(doc.page_content for doc in docs)


def format_gecmis(gecmis):
    if not gecmis:
        return ""
    lines = []
    for s, c in gecmis:
        lines.append(f"Kullanıcı: {s}")
        lines.append(f"Asistan: {c}")
    return "\n".join(lines)


async def answer(soru, store, gecmis=None, kaynak=None):
    """
    Soruyu RAG zincirine besleyerek yanıtlar ve kaynak gösterimini (citation) döner.
    Gerektiğinde 'kaynak' filtresi uygular. Fallback desteği içerir.
    """
    try:
        gecmis_str = format_gecmis(gecmis)
        
        # T13 MMR Konfigürasyonu: Sadece kaynak yorumlar olduğunda MMR açıyoruz
        if kaynak == "yorumlar":
            retriever = store.as_retriever(
                search_type="mmr",
                search_kwargs={"k": 4, "fetch_k": 20, "filter": {"kaynak": "yorumlar"}}
            )
        else:
            search_kwargs = {}
            if kaynak:
                search_kwargs["filter"] = {"kaynak": kaynak}
            retriever = store.as_retriever(search_type="similarity", search_kwargs=search_kwargs)
        model = ChatGoogleGenerativeAI(model=settings.llm_model)
        
        # LCEL Paralel Zincir (T11)
        setup_and_retrieval = RunnableParallel(
            context=itemgetter("question") | retriever,
            question=itemgetter("question"),
            gecmis=itemgetter("gecmis")
        )
        
        prompt_input = {
            "context": lambda x: format_docs(x["context"]),
            "question": itemgetter("question"),
            "gecmis": itemgetter("gecmis")
        }
        chain = (
            setup_and_retrieval
            | {
                "cevap": prompt_input | PROMPT | model | StrOutputParser(),
                "docs": itemgetter("context")
            }
        )
        
        res = await asyncio.wait_for(
            chain.ainvoke({"question": soru, "gecmis": gecmis_str}),
            timeout=settings.llm_timeout_sn
        )
        
        # Kaynakları biçimlendirme (T11)
        kaynaklar = []
        cevap_temiz = res["cevap"].strip().lower()
        if "bu bilgi elimde yok" not in cevap_temiz:
            for doc in res["docs"]:
                k_adi = doc.metadata.get("kaynak", "bilinmiyor")
                parca = doc.page_content[:80] + "..." if len(doc.page_content) > 80 else doc.page_content
                item = {"kaynak": k_adi, "parca": parca}
                if item not in kaynaklar:
                    kaynaklar.append(item)
                
        return {
            "cevap": res["cevap"],
            "kaynaklar": kaynaklar
        }
    except Exception:
        # Fallback Gate: Yapay zeka veya bağlantı hatasında 500 vermeden güvenli yanıt döner
        return {
            "cevap": "Üzgünüm, yanıt üretilirken bir sorun oluştu.",
            "kaynaklar": []
        }


async def answer_stream(soru, store, gecmis=None, kaynak=None):
    """
    Soruyu RAG zincirine besleyerek akış (streaming) yanıtı üretir (astream).
    """
    try:
        gecmis_str = format_gecmis(gecmis)
        
        if kaynak == "yorumlar":
            retriever = store.as_retriever(
                search_type="mmr",
                search_kwargs={"k": 4, "fetch_k": 20, "filter": {"kaynak": "yorumlar"}}
            )
        else:
            search_kwargs = {}
            if kaynak:
                search_kwargs["filter"] = {"kaynak": kaynak}
            retriever = store.as_retriever(search_type="similarity", search_kwargs=search_kwargs)
            
        model = ChatGoogleGenerativeAI(model=settings.llm_model)
        
        # Dokümanları çekiyoruz
        docs = await retriever.ainvoke(soru)
        context_str = format_docs(docs)
        
        chain = PROMPT | model | StrOutputParser()
        
        full_text = ""
        async for chunk in chain.astream({"context": context_str, "question": soru, "gecmis": gecmis_str}):
            full_text += chunk
            yield chunk, None
            
        kaynaklar = []
        cevap_temiz = full_text.strip().lower()
        if "bu bilgi elimde yok" not in cevap_temiz:
            for doc in docs:
                k_adi = doc.metadata.get("kaynak", "bilinmiyor")
                parca = doc.page_content[:80] + "..." if len(doc.page_content) > 80 else doc.page_content
                item = {"kaynak": k_adi, "parca": parca}
                if item not in kaynaklar:
                    kaynaklar.append(item)
                    
        yield None, (full_text, kaynaklar)
    except Exception:
        yield None, ("Üzgünüm, yanıt üretilirken bir sorun oluştu.", [])


if __name__ == "__main__":
    # verify: bu çıktıları elle kontrol et
    print(answer("E01 hatası ne demek?"))          # -> su haznesi boş
    print(answer("A123 siparişim nerede?"))         # -> kargoda
    print(answer("SN-1002 garantim geçerli mi?"))   # -> süresi dolmuş
    print(answer("Bitcoin fiyatı kaç?"))            # -> bu bilgi elimde yok


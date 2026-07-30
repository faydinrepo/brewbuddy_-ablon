import asyncio
import logging
import time
from operator import itemgetter
from pathlib import Path
from app.core.config import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_postgres import PGVector
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from sqlalchemy.ext.asyncio import create_async_engine

from app.services.hybrid_retriever import get_bm25_retriever, ReciprocalRankFusionRetriever
from app.services.query_rewriter import zenginlestirilmis_sorgu_uret

logger = logging.getLogger("brewbuddy.telemetry")

DATA_DIR = Path(__file__).parent.parent.parent / "data"

PROMPT = ChatPromptTemplate.from_template(
    "Sen BrewBuddy kahve makineleri için nazik, bilgili ve akıllı bir yapay zeka asistanısın.\n"
    "Kullanıcı 'naber', 'selam', 'merhaba', 'nasılsın' gibi selamlaşma ifadeleri kullandığında veya kimliğini/amacını sorduğunda, "
    "samimi ve doğal bir şekilde BrewBuddy asistanı olduğunu belirt ve yardımcı olabileceğini söyle.\n\n"
    "Kullanıcı önceki mesajlar, cevap yöntemi veya konuşmanın akışı hakkında soru sorduğunda (örneğin 'bunu nasıl cevapladın', 'ne demek istedin'), "
    "konuşma geçmişini göz önüne alarak doğal Türkçe ile açıklama yap.\n\n"
    "Kahve makinesi, ürünler, teknik hatalar ve destek sorularında ise aşağıdaki bağlamı kullan:\n"
    "- Çıktında KESİNLİKLE '### Soru:' gibi ham veritabanı başlıklarını veya hashtag sembollerini yineleme.\n"
    "- Yanıtı doğrudan, anlaşılır ve Türkçe olarak ver.\n"
    "- Bağlamda ilgili bilgi yoksa nazikçe 'Bu bilgi belgelerimde yer almıyor.' de.\n\n"
    "Konuşma Geçmişi:\n{gecmis}\n\n"
    "Bağlam:\n{context}\n\n"
    "Kullanıcı Sorusu: {question}"
)


def get_pgvector_store(embeddings, connection_url=None):
    """
    PostgreSQL pgvector vektör deposunu döndürür.
    asyncpg sürücüsü ile uyum için create_extension=False kullanılır.
    """
    engine = create_async_engine(settings.database_url)
    return PGVector(
        embeddings=embeddings,
        connection=engine,
        collection_name="brewbuddy",
        use_jsonb=True,
        create_extension=False,
    )


def format_docs(docs):
    """Doküman listesini tek bir metin halinde birleştirir."""
    if not docs:
        return ""
    return "\n\n".join(doc.page_content for doc in docs)


def format_gecmis(gecmis):
    if not gecmis:
        return ""
    lines = []
    for s, c in gecmis:
        lines.append(f"Kullanıcı: {s}")
        lines.append(f"Asistan: {c}")
    return "\n".join(lines)


async def akilli_sorgu_hazirla(soru: str, gecmis_str: str) -> str:
    # Eğer soru net bir hata kodu veya kısa soruysa 3 saniyelik ekstra LLM zenginleştirme çağrısını atla
    kucuk = soru.lower()
    hata_kodu_var = any(code in kucuk for code in ["e01", "e02", "e03", "e04", "e05", "e06", "e07", "e08"])
    if (hata_kodu_var or len(soru.split()) <= 4) and not gecmis_str:
        return soru
    return await zenginlestirilmis_sorgu_uret(soru, gecmis_str)

async def answer(soru, store, gecmis=None, kaynak=None):
    """
    Soruyu Hibrit RAG zincirine (Query Rewriting + BM25 + PGVector RRF Fusion) besleyerek yanıtlar.
    """
    t0 = time.perf_counter()
    try:
        gecmis_str = format_gecmis(gecmis)
        
        # 1. Akıllı Sorgu Zenginleştirme (Gereksiz LLM çağrısını atlar)
        t_rewrite_start = time.perf_counter()
        arama_sorgusu = await akilli_sorgu_hazirla(soru, gecmis_str)
        t_rewrite_end = time.perf_counter()

        # 2. Vektör Araması & BM25 Hibrit Arama (top_k=2 ile ultra hızlı yanıt)
        t_retrieval_start = time.perf_counter()
        search_kwargs = {}
        if kaynak:
            search_kwargs["filter"] = {"kaynak": kaynak}
        
        vector_retriever = store.as_retriever(search_type="similarity", search_kwargs=search_kwargs)
        bm25_retriever = get_bm25_retriever()
        
        hybrid_retriever = ReciprocalRankFusionRetriever(
            vector_retriever=vector_retriever,
            bm25_retriever=bm25_retriever,
            top_k=2,
            kaynak_filter=kaynak
        )
        
        docs = await hybrid_retriever._aget_relevant_documents(arama_sorgusu)
        t_retrieval_end = time.perf_counter()
        context_str = format_docs(docs)

        model = ChatGoogleGenerativeAI(model=settings.llm_model)
        chain = PROMPT | model | StrOutputParser()

        res_text = await asyncio.wait_for(
            chain.ainvoke({"context": context_str, "question": soru, "gecmis": gecmis_str}),
            timeout=settings.llm_timeout_sn
        )
        
        t_total = (time.perf_counter() - t0) * 1000
        logger.info(
            f"\n📊 [LOCAL TELEMETRY]\n"
            f"  ├─ 💬 Soru: '{soru}'\n"
            f"  ├─ ✍️ Query Rewriting ({int((t_rewrite_end - t_rewrite_start)*1000)}ms): '{arama_sorgusu}'\n"
            f"  ├─ 🔍 Hibrit Retrieval ({int((t_retrieval_end - t_retrieval_start)*1000)}ms): {len(docs)} doküman çekildi\n"
            f"  └─ ⏱️ Toplam Yanıt Süresi: {int(t_total)}ms\n"
        )
        
        # Kaynakları biçimlendirme
        kaynaklar = []
        cevap_temiz = res_text.strip().lower()
        if "bu bilgi elimde yok" not in cevap_temiz and "belgelerimde yer almıyor" not in cevap_temiz:
            for doc in docs:
                k_adi = doc.metadata.get("kaynak", "bilinmiyor")
                parca = doc.page_content[:80] + "..." if len(doc.page_content) > 80 else doc.page_content
                item = {"kaynak": k_adi, "parca": parca}
                if item not in kaynaklar:
                    kaynaklar.append(item)
                
        return {
            "cevap": res_text,
            "kaynaklar": kaynaklar,
            "zenginlestirilmis_soru": arama_sorgusu
        }
    except (asyncio.TimeoutError, TimeoutError):
        raise
    except Exception:
        # Fallback Gate: Yapay zeka veya bağlantı hatasında 500 vermeden güvenli yanıt döner
        return {
            "cevap": "Üzgünüm, yanıt üretilirken bir sorun oluştu.",
            "kaynaklar": []
        }


async def answer_stream(soru, store, gecmis=None, kaynak=None):
    """
    Soruyu Hibrit RAG zincirine besleyerek akış (streaming) yanıtı üretir.
    """
    try:
        gecmis_str = format_gecmis(gecmis)
        
        # 1. Akıllı Sorgu Zenginleştirme (Gereksiz LLM çağrısını atlar)
        arama_sorgusu = await akilli_sorgu_hazirla(soru, gecmis_str)

        # 2. Vektör Araması & BM25 Hibrit Arama (top_k=2 ile ultra hızlı yanıt)
        search_kwargs = {}
        if kaynak:
            search_kwargs["filter"] = {"kaynak": kaynak}
            
        vector_retriever = store.as_retriever(search_type="similarity", search_kwargs=search_kwargs)
        bm25_retriever = get_bm25_retriever()

        hybrid_retriever = ReciprocalRankFusionRetriever(
            vector_retriever=vector_retriever,
            bm25_retriever=bm25_retriever,
            top_k=2,
            kaynak_filter=kaynak
        )
        
        docs = await hybrid_retriever._aget_relevant_documents(arama_sorgusu)
        context_str = format_docs(docs)
        
        model = ChatGoogleGenerativeAI(model=settings.llm_model)
        chain = PROMPT | model | StrOutputParser()
        
        full_text = ""
        async for chunk in chain.astream({"context": context_str, "question": soru, "gecmis": gecmis_str}):
            full_text += chunk
            yield chunk, None
            
        kaynaklar = []
        cevap_temiz = full_text.strip().lower()
        if "bu bilgi elimde yok" not in cevap_temiz and "belgelerimde yer almıyor" not in cevap_temiz:
            for doc in docs:
                k_adi = doc.metadata.get("kaynak", "bilinmiyor")
                parca = doc.page_content[:80] + "..." if len(doc.page_content) > 80 else doc.page_content
                item = {"kaynak": k_adi, "parca": parca}
                if item not in kaynaklar:
                    kaynaklar.append(item)
                    
        yield None, (full_text, kaynaklar, arama_sorgusu)
    except Exception:
        yield None, ("Üzgünüm, yanıt üretilirken bir sorun oluştu.", [], "")

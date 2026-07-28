import asyncio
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


async def answer(soru, store, gecmis=None, kaynak=None):
    """
    Soruyu Hibrit RAG zincirine (Query Rewriting + BM25 + PGVector RRF Fusion) besleyerek yanıtlar.
    """
    try:
        gecmis_str = format_gecmis(gecmis)
        
        # 1. Sorgu Zenginleştirme (Query Rewriting)
        arama_sorgusu = await zenginlestirilmis_sorgu_uret(soru, gecmis_str)

        # 2. Vektör Araması & BM25 Hibrit Arama Arayıcısı
        search_kwargs = {}
        if kaynak:
            search_kwargs["filter"] = {"kaynak": kaynak}
        
        vector_retriever = store.as_retriever(search_type="similarity", search_kwargs=search_kwargs)
        bm25_retriever = get_bm25_retriever()
        
        hybrid_retriever = ReciprocalRankFusionRetriever(
            vector_retriever=vector_retriever,
            bm25_retriever=bm25_retriever,
            top_k=4,
            kaynak_filter=kaynak
        )
        
        docs = await hybrid_retriever._aget_relevant_documents(arama_sorgusu)
        context_str = format_docs(docs)

        model = ChatGoogleGenerativeAI(model=settings.llm_model)
        chain = PROMPT | model | StrOutputParser()

        res_text = await asyncio.wait_for(
            chain.ainvoke({"context": context_str, "question": soru, "gecmis": gecmis_str}),
            timeout=settings.llm_timeout_sn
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
    Soruyu Hibrit RAG zincirine besleyerek akış (streaming) yanıtı üretir.
    """
    try:
        gecmis_str = format_gecmis(gecmis)
        
        # 1. Sorgu Zenginleştirme (Query Rewriting)
        arama_sorgusu = await zenginlestirilmis_sorgu_uret(soru, gecmis_str)

        # 2. Vektör Araması & BM25 Hibrit Arama
        search_kwargs = {}
        if kaynak:
            search_kwargs["filter"] = {"kaynak": kaynak}
            
        vector_retriever = store.as_retriever(search_type="similarity", search_kwargs=search_kwargs)
        bm25_retriever = get_bm25_retriever()

        hybrid_retriever = ReciprocalRankFusionRetriever(
            vector_retriever=vector_retriever,
            bm25_retriever=bm25_retriever,
            top_k=4,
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
                    
        yield None, (full_text, kaynaklar)
    except Exception:
        yield None, ("Üzgünüm, yanıt üretilirken bir sorun oluştu.", [])

import asyncio
from operator import itemgetter
from pathlib import Path
from app.core.config import settings
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_postgres import PGVector
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel
from sqlalchemy.ext.asyncio import create_async_engine

DATA_DIR = Path(__file__).parent.parent.parent / "data"

PROMPT = ChatPromptTemplate.from_template(
    "Sen BrewBuddy kahve makineleri için yardımcı bir yapay zeka asistanısın. "
    "Kullanıcı 'naber', 'selam', 'merhaba', 'nasılsın' gibi selamlaşma ifadeleri kullandığında veya kimliğini/amacını sorduğunda, "
    "nazik, samimi ve doğal bir şekilde BrewBuddy asistanı olduğunu söyle, hal hatır sorup kahve makineniz hakkında nasıl yardımcı olabileceğini belirt.\n"
    "Kahve makinesi, ürünler, teknik hatalar ve destek sorularında ise SADECE aşağıdaki bağlamı kullan. Bağlamda ilgili bilgi yoksa 'bu bilgi elimde yok' de.\n\n"
    "Konuşma Geçmişi:\n{gecmis}\n"
    "Bağlam: {context} — Soru: {question}"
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

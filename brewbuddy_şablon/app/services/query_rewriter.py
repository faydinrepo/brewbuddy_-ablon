import asyncio
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.core.config import settings

REWRITE_PROMPT = ChatPromptTemplate.from_template(
    "Sen bir RAG arama sorgusu zenginleştirme (Query Expansion) uzmanısın.\n"
    "Görevin: Kullanıcının sorduğu kısa, eksik veya samimi soruyu, kahve makinesi dokümanlarında (kılavuz, SSS, arıza kodları) "
    "en doğru bilgiyi bulmak için açık, teknik ve detaylı bir arama sorgusuna dönüştürmektir.\n\n"
    "Kurallar:\n"
    "1. Kesinlikle cevap verme, sadece arama sorgusu cümlesini üret.\n"
    "2. Sadece Türkçe arama terimleri kullan.\n"
    "3. Eğer soru zaten açıksa veya selamlaşma/kimlik sorusu ise soruyu değiştirmeden olduğu gibi döndür.\n\n"
    "Konuşma Geçmişi: {gecmis}\n"
    "Kullanıcı Sorusu: {question}\n\n"
    "Arama Sorgusu:"
)

async def zenginlestirilmis_sorgu_uret(soru: str, gecmis_str: str = "") -> str:
    # 5 kelimeden uzun ve anlaşılır sorularda LLM çağırmadan direkt orijinal soruyu dönebiliriz (hız optimizasyonu)
    soru_temiz = soru.strip()
    if len(soru_temiz.split()) >= 6:
        return soru_temiz

    try:
        model = ChatGoogleGenerativeAI(model=settings.llm_model, temperature=0.0)
        chain = REWRITE_PROMPT | model | StrOutputParser()
        yeni_sorgu = await asyncio.wait_for(
            chain.ainvoke({"question": soru_temiz, "gecmis": gecmis_str}),
            timeout=5.0
        )
        res = yeni_sorgu.strip()
        return res if res else soru_temiz
    except Exception as e:
        # Fallback: Herhangi bir hatada orijinal soruyu kullan
        return soru_temiz

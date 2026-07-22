import uuid
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.rag import answer
from app.db import repository
from app.schemas.chat import ChatIn, ResetIn, ChatOut

router = APIRouter()

@router.post("/chat", response_model=ChatOut)
async def chat(body: ChatIn, request: Request, db: AsyncSession = Depends(get_db)):
    sid = body.session_id or str(uuid.uuid4())
    
    # TTL Kontrolü: Belirtilen süre boyunca işlem yapılmadıysa geçmişi temizle
    await repository.ttl_uygula(db, sid)
    
    # Geçmişi veritabanından al
    gecmis = await repository.gecmis_getir(db, sid)
    
    # Cevabı geçmişi de göndererek asenkron üretiyoruz
    res = await answer(body.soru, request.app.state.store, gecmis=gecmis, kaynak=body.kaynak)
    cevap = res["cevap"]
    kaynaklar = res["kaynaklar"]
    
    # Bu turdaki soru-cevap ikilisini veritabanına kaydediyoruz
    await repository.tur_ekle(db, sid, body.soru, cevap)
    
    # Hem cevabı, session_id'yi hem de kaynakları geri döndürüyoruz
    return ChatOut(cevap=cevap, session_id=sid, kaynaklar=kaynaklar)

@router.post("/reset")
async def reset(body: ResetIn, db: AsyncSession = Depends(get_db)):
    await repository.sifirla(db, body.session_id)
    return {"durum": "temizlendi"}

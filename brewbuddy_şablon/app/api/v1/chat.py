import uuid
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.core.config import settings
from app.services.rag import answer
from app.db import repository

router = APIRouter()

class ChatIn(BaseModel):
    soru: str = Field(..., max_length=settings.soru_max_len)
    session_id: str | None = None
    kaynak: str | None = None

class ResetIn(BaseModel):
    session_id: str

@router.post("/chat")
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
    return {"cevap": cevap, "session_id": sid, "kaynaklar": kaynaklar}

@router.post("/reset")
async def reset(body: ResetIn, db: AsyncSession = Depends(get_db)):
    await repository.sifirla(db, body.session_id)
    return {"durum": "temizlendi"}

import json
import uuid
from fastapi import APIRouter, Depends, Request, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.rag import answer, answer_stream
from app.services.transcribe import ses_metne_cevir
from app.db import repository
from app.schemas.chat import ChatIn, ResetIn, ChatOut

router = APIRouter()

@router.get("/sessions")
async def get_sessions(db: AsyncSession = Depends(get_db)):
    oturumlar = await repository.oturumlari_getir(db)
    return {"oturumlar": oturumlar}

@router.get("/history/{session_id}")
async def get_history(session_id: str, db: AsyncSession = Depends(get_db)):
    mesajlar = await repository.oturum_detay_getir(db, session_id)
    return {"session_id": session_id, "mesajlar": mesajlar}

@router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    audio_bytes = await file.read()
    mime_type = file.content_type or "audio/webm"
    metin = ses_metne_cevir(audio_bytes, mime_type=mime_type)
    return {"metin": metin}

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
    
    # Bu turdaki soru-cevap ikilisini kaynaklar ile veritabanına kaydediyoruz
    await repository.tur_ekle(db, sid, body.soru, cevap, kaynaklar=kaynaklar)
    
    # Hem cevabı, session_id'yi hem de kaynakları geri döndürüyoruz
    return ChatOut(cevap=cevap, session_id=sid, kaynaklar=kaynaklar)

@router.post("/chat/stream")
async def chat_stream(body: ChatIn, request: Request, db: AsyncSession = Depends(get_db)):
    sid = body.session_id or str(uuid.uuid4())
    await repository.ttl_uygula(db, sid)
    gecmis = await repository.gecmis_getir(db, sid)
    
    async def event_generator():
        async for chunk, final_result in answer_stream(body.soru, request.app.state.store, gecmis=gecmis, kaynak=body.kaynak):
            if chunk is not None:
                payload = json.dumps({"token": chunk, "session_id": sid}, ensure_ascii=False)
                yield f"data: {payload}\n\n"
            elif final_result is not None:
                full_text, kaynaklar = final_result
                # Akış tamamlandığında veritabanına tam yanıt ve kaynaklar yazılıyor
                await repository.tur_ekle(db, sid, body.soru, full_text, kaynaklar=kaynaklar)
                payload = json.dumps({"session_id": sid, "kaynaklar": kaynaklar, "done": True}, ensure_ascii=False)
                yield f"data: {payload}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@router.post("/reset")
async def reset(body: ResetIn, db: AsyncSession = Depends(get_db)):
    await repository.sifirla(db, body.session_id)
    return {"durum": "temizlendi"}

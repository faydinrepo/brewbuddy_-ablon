import json
import os
import time
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, Request, UploadFile, File, Form, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from app.core.limiter import limiter
from app.db.session import get_db
from app.services.rag import answer, answer_stream
from app.services.transcribe import ses_metne_cevir
from app.services.hybrid_retriever import get_bm25_retriever, DATA_DIR
from app.db import repository
from app.schemas.chat import ChatIn, ResetIn, ChatOut
from app.api.v1.auth import get_mevcut_kullanici, get_zorunlu_kullanici
from app.db.models import Kullanici

router = APIRouter()

@router.get("/sessions")
async def get_sessions(
    db: AsyncSession = Depends(get_db),
    kullanici: Kullanici = Depends(get_zorunlu_kullanici)
):
    oturumlar = await repository.oturumlari_getir(db, kullanici_id=kullanici.id)
    return {"oturumlar": oturumlar}

@router.get("/history/{session_id}")
async def get_history(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    kullanici: Kullanici = Depends(get_zorunlu_kullanici)
):
    mesajlar = await repository.oturum_detay_getir(db, session_id, kullanici_id=kullanici.id)
    return {"session_id": session_id, "mesajlar": mesajlar}

@router.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    _me: Kullanici = Depends(get_zorunlu_kullanici)
):
    audio_bytes = await file.read()
    mime_type = file.content_type or "audio/webm"
    metin = await asyncio.to_thread(ses_metne_cevir, audio_bytes, mime_type=mime_type)
    return {"metin": metin}

@router.post("/admin/ingest")
async def admin_ingest(
    request: Request,
    file: UploadFile = File(...),
    kaynak: str = Form(None),
    _admin: Kullanici = Depends(get_zorunlu_kullanici)
):
    """
    Dinamik Belge Yükleme Endpoint'i:
    PDF veya TXT/MD dosyalarını alır, data/ klasörüne kaydeder, parçalayarak
    hem PGVector veritabanına ekler hem de BM25 indeksini canlı yeniden yükler.
    """
    if not DATA_DIR.exists():
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Path traversal filtresi: yalnız dosya adını al
    raw_filename = file.filename or "uploaded_doc.txt"
    filename = Path(raw_filename).name
    file_path = DATA_DIR / filename
    
    file_bytes = await file.read()
    with open(file_path, "wb") as f:
        f.write(file_bytes)

    kaynak_adi = (kaynak or Path(filename).stem).strip().lower()
    content = ""

    if filename.lower().endswith(".pdf"):
        reader = PdfReader(str(file_path))
        for page in reader.pages:
            content += (page.extract_text() or "") + "\n"
    else:
        content = file_bytes.decode("utf-8", errors="ignore")

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    split_docs = splitter.create_documents(
        texts=[content],
        metadatas=[{"kaynak": kaynak_adi, "dosya": filename}]
    )

    # 1. PGVector veritabanına dinamik ekle
    store = getattr(request.app.state, "store", None)
    if store:
        try:
            store.add_documents(split_docs)
        except Exception as e:
            print("PGVector add_documents uyarısı:", e)

    # 2. BM25 indeksini canlı yeniden yükle
    get_bm25_retriever(force_reload=True)

    return {
        "durum": "basarili",
        "dosya": filename,
        "kaynak": kaynak_adi,
        "chunk_sayisi": len(split_docs)
    }

@router.post("/chat", response_model=ChatOut)
@limiter.limit("8/minute")
async def chat(
    request: Request,
    body: ChatIn,
    db: AsyncSession = Depends(get_db),
    kullanici: Kullanici | None = Depends(get_mevcut_kullanici)
):
    t0 = time.perf_counter()
    sid = body.session_id or str(uuid.uuid4())
    await repository.ttl_uygula(db, sid)
    gecmis = await repository.gecmis_getir(db, sid)
    
    res = await answer(body.soru, request.app.state.store, gecmis=gecmis, kaynak=body.kaynak)
    cevap = res["cevap"]
    kaynaklar = res["kaynaklar"]
    zenginlestirilmis = res.get("zenginlestirilmis_soru", "")
    sure_ms = int((time.perf_counter() - t0) * 1000)
    
    k_id = kullanici.id if kullanici else None
    await repository.tur_ekle(db, sid, body.soru, cevap, kaynaklar=kaynaklar, kullanici_id=k_id)
    await repository.telemetri_ekle(db, body.soru, zenginlestirilmis, len(kaynaklar), sure_ms)
    return ChatOut(cevap=cevap, session_id=sid, kaynaklar=kaynaklar)

@router.post("/chat/stream")
@limiter.limit("8/minute")
async def chat_stream(
    request: Request,
    body: ChatIn,
    db: AsyncSession = Depends(get_db),
    kullanici: Kullanici | None = Depends(get_mevcut_kullanici)
):
    t0 = time.perf_counter()
    sid = body.session_id or str(uuid.uuid4())
    await repository.ttl_uygula(db, sid)
    gecmis = await repository.gecmis_getir(db, sid)
    k_id = kullanici.id if kullanici else None
    
    async def event_generator():
        async for chunk, final_result in answer_stream(body.soru, request.app.state.store, gecmis=gecmis, kaynak=body.kaynak):
            if chunk is not None:
                payload = json.dumps({"token": chunk, "session_id": sid}, ensure_ascii=False)
                yield f"data: {payload}\n\n"
            elif final_result is not None:
                full_text, kaynaklar, zenginlestirilmis = final_result
                sure_ms = int((time.perf_counter() - t0) * 1000)
                await repository.tur_ekle(db, sid, body.soru, full_text, kaynaklar=kaynaklar, kullanici_id=k_id)
                await repository.telemetri_ekle(db, body.soru, zenginlestirilmis, len(kaynaklar), sure_ms)
                payload = json.dumps({"session_id": sid, "kaynaklar": kaynaklar, "done": True}, ensure_ascii=False)
                yield f"data: {payload}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@router.get("/admin/telemetry")
async def get_telemetry(
    db: AsyncSession = Depends(get_db),
    _admin: Kullanici = Depends(get_zorunlu_kullanici)
):
    rows = await repository.telemetri_getir(db, limit=30)
    toplam_sure = sum(r.sure_ms for r in rows) if rows else 0
    ort_sure = int(toplam_sure / len(rows)) if rows else 0
    return {
        "toplam_sorgu": len(rows),
        "ortalama_sure_ms": ort_sure,
        "kayitlar": [
            {
                "id": r.id,
                "soru": r.soru,
                "zenginlestirilmis_soru": r.zenginlestirilmis_soru or "-",
                "kaynak_sayisi": r.kaynak_sayisi,
                "sure_ms": r.sure_ms,
                "tarih": r.olusturuldu.strftime("%d.%m.%Y %H:%M:%S")
            }
            for r in rows
        ]
    }

@router.post("/reset")
async def reset(
    body: ResetIn,
    db: AsyncSession = Depends(get_db),
    kullanici: Kullanici | None = Depends(get_mevcut_kullanici)
):
    k_id = kullanici.id if kullanici else None
    await repository.sifirla(db, body.session_id, kullanici_id=k_id)
    return {"durum": "temizlendi"}

@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    kullanici: Kullanici = Depends(get_zorunlu_kullanici)
):
    await repository.sifirla(db, session_id, kullanici_id=kullanici.id)
    return {"durum": "silindi", "session_id": session_id}

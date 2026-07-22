import time
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from pydantic import BaseModel
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.core.config import settings
from app.services.rag import answer, safe_load_faiss, INDEX_DIR

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load FAISS index once at boot
    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embed_model)
    app.state.store = safe_load_faiss(INDEX_DIR, embeddings)
    yield
    # Shutdown: Dispose database engine connection pool
    from app.db.session import engine
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

# SESSIONS: session_id -> {"gecmis": [(soru, cevap), ...], "son": timestamp}
SESSIONS: dict[str, dict] = {}


class ChatIn(BaseModel):
    soru: str
    session_id: str | None = None
    kaynak: str | None = None


class ResetIn(BaseModel):
    session_id: str


@app.post("/chat")
async def chat(body: ChatIn, request: Request):
    sid = body.session_id or str(uuid.uuid4())
    now = time.time()
    
    # Session yoksa oluştur
    if sid not in SESSIONS:
        SESSIONS[sid] = {"gecmis": [], "son": now}
        
    session = SESSIONS[sid]
    
    # TTL Kontrolü: 30 dakika (1800 saniye) boyunca işlem yapılmadıysa geçmişi temizle
    if now - session["son"] > 1800:
        session["gecmis"] = []
        
    gecmis = session["gecmis"]
    
    # Cevabı geçmişi de göndererek asenkron üretiyoruz
    res = await answer(body.soru, request.app.state.store, gecmis=gecmis, kaynak=body.kaynak)
    cevap = res["cevap"]
    kaynaklar = res["kaynaklar"]
    
    # Bu turdaki soru-cevap ikilisini geçmişe kaydediyoruz
    gecmis.append((body.soru, cevap))
    session["son"] = now
    
    # Max History Kontrolü: Son 5 turu (10 mesaj) koru, daha eski olanları sil
    if len(gecmis) > 5:
        gecmis.pop(0)
        
    # Hem cevabı, session_id'yi hem de kaynakları geri döndürüyoruz
    return {"cevap": cevap, "session_id": sid, "kaynaklar": kaynaklar}


@app.post("/reset")
async def reset(body: ResetIn):
    SESSIONS.pop(body.session_id, None)
    return {"durum": "temizlendi"}



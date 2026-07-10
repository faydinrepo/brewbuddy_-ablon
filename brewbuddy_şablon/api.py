"""Son parça — FastAPI ile RAG chain'i dışarı aç. docs/tasks/task1.md son göreve bak.
Çalıştır: uvicorn api:app --reload   ->  http://127.0.0.1:8000/docs"""
import uuid
from fastapi import FastAPI
from pydantic import BaseModel
from rag import answer

app = FastAPI()

# SESSIONS: session_id -> [(soru, cevap), ...] listesi
SESSIONS: dict[str, list] = {}


class ChatIn(BaseModel):
    soru: str
    session_id: str | None = None


@app.post("/chat")
def chat(body: ChatIn):
    # session_id yoksa yeni bir UUID oluşturuyoruz
    sid = body.session_id or str(uuid.uuid4())
    
    # Bu oturumun geçmişini depodan alıyoruz (yoksa boş liste oluşturur)
    gecmis = SESSIONS.setdefault(sid, [])
    
    # Cevabı üretiyoruz (T5 adımında geçmişi de zincire dahil edeceğiz)
    cevap = answer(body.soru)
    
    # Bu turdaki soru-cevap ikilisini geçmişe kaydediyoruz
    gecmis.append((body.soru, cevap))
    
    # Hem cevabı hem de session_id'yi geri döndürüyoruz
    return {"cevap": cevap, "session_id": sid}

# verify: uvicorn ile aç, /docs'tan /chat'i dene: {"soru": "A123 nerede?"} -> kargoda

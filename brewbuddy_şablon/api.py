"""Son parça — FastAPI ile RAG chain'i dışarı aç. TASKS.md son göreve bak.
Çalıştır: uvicorn api:app --reload   ->  http://127.0.0.1:8000/docs"""
from fastapi import FastAPI
from rag import answer
app = FastAPI()
# TODO: POST /chat {"soru": "..."} -> answer(soru) döndür
@app.post("/chat")
def chat(body: dict):       
    return {"cevap": answer(body["soru"])}
# verify: uvicorn ile aç, /docs'tan /chat'i dene: "A123 nerede?" -> kargoda

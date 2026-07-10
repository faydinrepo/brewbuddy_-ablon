"""Son parça — FastAPI ile RAG chain'i dışarı aç. docs/tasks/task1.md son göreve bak.
Çalıştır: uvicorn api:app --reload   ->  http://127.0.0.1:8000/docs"""
from fastapi import FastAPI
from pydantic import BaseModel
from rag import answer

app = FastAPI()


class ChatIn(BaseModel):
    soru: str


@app.post("/chat")
def chat(body: ChatIn):
    return {"cevap": answer(body.soru)}
# verify: uvicorn ile aç, /docs'tan /chat'i dene: {"soru": "A123 nerede?"} -> kargoda

from pydantic import BaseModel, Field
from app.core.config import settings

class ChatIn(BaseModel):
    soru: str = Field(..., min_length=1, max_length=settings.soru_max_len)
    session_id: str | None = None
    kaynak: str | None = None

class ResetIn(BaseModel):
    session_id: str

class KaynakItem(BaseModel):
    kaynak: str
    parca: str

class ChatOut(BaseModel):
    cevap: str
    session_id: str
    kaynaklar: list[KaynakItem]

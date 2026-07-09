"""Kilitli stack ayarları. .env'i yükler, model adını sabitler."""
from dotenv import load_dotenv

load_dotenv()  # .env -> GOOGLE_API_KEY

LLM_MODEL = "gemini-3.5-flash"                 # KİLİTLİ — güncellendi (3.5-flash aktif sürüm)
EMBED_MODEL = "models/gemini-embedding-001"    # KİLİTLİ — değiştirme


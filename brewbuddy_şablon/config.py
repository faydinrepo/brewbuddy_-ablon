"""Kilitli stack ayarları. .env'i yükler, model adını sabitler."""
from dotenv import load_dotenv

load_dotenv()  # .env -> GOOGLE_API_KEY

LLM_MODEL = "gemini-3.1-flash-lite"            # KİLİTLİ — değiştirme
EMBED_MODEL = "models/gemini-embedding-001"    # KİLİTLİ — değiştirme


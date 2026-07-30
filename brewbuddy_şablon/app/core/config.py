"""Kilitli stack ayarları. .env'i yükler, model adını sabitler."""
import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    google_api_key: str                       # zorunlu — yoksa açılışta patla
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/brewbuddy"
    llm_model: str = "gemini-3.1-flash-lite"          # KİLİTLİ
    embed_model: str = "models/gemini-embedding-001"  # KİLİTLİ
    chunk_size: int = 500
    chunk_overlap: int = 50
    session_ttl_sn: int = 1800                # T18 TTL
    max_history: int = 5                       # T18 max tur
    soru_max_len: int = 2000                   # T18 input guard
    llm_timeout_sn: int = 30                   # T16 timeout
    cors_origins: str = "http://localhost:5173,http://localhost:8000,http://127.0.0.1:8000,http://127.0.0.1:5173"   # T19 CORS (virgülle ayrılmış)
    jwt_secret_key: str = "brewbuddy_super_secret_jwt_key_2026_production"
    langchain_tracing_v2: str = "false"
    langchain_api_key: str = ""
    langchain_project: str = "brewbuddy-ai"

settings = Settings()

# LangChain'in os.environ üzerinden key'e erişebilmesi için eşitleme yapıyoruz
os.environ["GOOGLE_API_KEY"] = settings.google_api_key

if settings.langchain_tracing_v2.lower() == "true":
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key
    os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project

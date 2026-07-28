import logging
import os
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.core.config import settings
from app.core.limiter import limiter
from app.services.rag import get_pgvector_store
from app.api.v1.chat import router as chat_router
from app.api.v1.auth import router as auth_router
from app.db.session import engine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("brewbuddy")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: PGVector deposunu bir kez yükle
    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embed_model)
    app.state.store = get_pgvector_store(embeddings)
    yield
    # Shutdown: bağlantı havuzunu kapat
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

@app.exception_handler(RateLimitExceeded)
async def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"hata": "⚠️ Çok fazla istek gönderdiniz! Lütfen bir dakika bekleyip tekrar deneyin."}
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def istek_id_middleware(request: Request, call_next):
    istek_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.istek_id = istek_id
    logger.info("%s %s %s", istek_id, request.method, request.url.path)
    response = await call_next(request)
    response.headers["X-Request-ID"] = istek_id
    return response

@app.exception_handler(TimeoutError)
async def timeout_handler(request: Request, exc: TimeoutError):
    return JSONResponse(status_code=504, content={"hata": "yanıt zaman aşımına uğradı"})

@app.exception_handler(OperationalError)
async def db_handler(request: Request, exc: OperationalError):
    return JSONResponse(status_code=503, content={"hata": "veritabanına ulaşılamıyor"})

@app.exception_handler(Exception)
async def genel_handler(request: Request, exc: Exception):
    istek_id = getattr(request.state, "istek_id", None)
    logger.exception("beklenmeyen hata istek_id=%s", istek_id)
    return JSONResponse(
        status_code=500,
        content={"hata": "beklenmeyen bir hata oluştu", "istek_id": istek_id},
    )

@app.get("/health")
async def health():
    return {"durum": "ok"}

@app.get("/ready")
async def ready():
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(status_code=503, content={"durum": "veritabanı hazır değil"})
    if getattr(app.state, "store", None) is None:
        return JSONResponse(status_code=503, content={"durum": "vektör deposu yüklü değil"})
    return {"durum": "ok"}

app.include_router(auth_router, prefix="/v1/auth")
app.include_router(chat_router, prefix="/v1")

# Single-Port Deployment: Prod build mevcutsa web/dist klasörünü "/" köküne bağla
web_dist_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web", "dist")
if os.path.exists(web_dist_path):
    app.mount("/", StaticFiles(directory=web_dist_path, html=True), name="static")

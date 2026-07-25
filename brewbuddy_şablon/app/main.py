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

from app.core.config import settings
from app.services.rag import get_pgvector_store
from app.api.v1.chat import router as chat_router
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

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def istek_id_middleware(request: Request, call_next):
    # Her isteğe izlenebilir bir id ver, header + log satırına bas
    istek_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.istek_id = istek_id
    logger.info("%s %s %s", istek_id, request.method, request.url.path)
    response = await call_next(request)
    response.headers["X-Request-ID"] = istek_id
    return response


@app.exception_handler(TimeoutError)
async def timeout_handler(request: Request, exc: TimeoutError):
    # LLM zaman aşımı (T16 wait_for) → 504
    return JSONResponse(status_code=504, content={"hata": "yanıt zaman aşımına uğradı"})


@app.exception_handler(OperationalError)
async def db_handler(request: Request, exc: OperationalError):
    # Postgres'e ulaşılamıyor → 503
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
    # Liveness: process ayakta mı — DB'ye bakmaz
    return {"durum": "ok"}


@app.get("/ready")
async def ready():
    # Readiness: DB erişilebilir + vektör deposu yüklü mü
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(status_code=503, content={"durum": "veritabanı hazır değil"})
    if getattr(app.state, "store", None) is None:
        return JSONResponse(status_code=503, content={"durum": "vektör deposu yüklü değil"})
    return {"durum": "ok"}


app.include_router(chat_router, prefix="/v1")

# Single-Port Deployment (T28): Prod build mevcutsa web/dist klasörünü "/" köküne bağla
web_dist_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web", "dist")
if os.path.exists(web_dist_path):
    app.mount("/", StaticFiles(directory=web_dist_path, html=True), name="static")

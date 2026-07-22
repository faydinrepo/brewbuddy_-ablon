from contextlib import asynccontextmanager
from fastapi import FastAPI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.core.config import settings
from app.services.rag import safe_load_faiss, INDEX_DIR
from app.api.v1.chat import router as chat_router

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

app.include_router(chat_router, prefix="/v1")



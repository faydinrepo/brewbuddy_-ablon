import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.core.config import settings
from app.db.models import Base
from app.db.session import get_db
from app.main import app
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.services.rag import get_pgvector_store

# Dev veritabanı (brewbuddy) yerine test veritabanını (brewbuddy_test) kullanıyoruz
TEST_DATABASE_URL = settings.database_url.rsplit('/', 1)[0] + '/brewbuddy_test'

@pytest.fixture
async def db():
    test_engine = create_async_engine(TEST_DATABASE_URL, pool_pre_ping=True)
    
    # Test başlamadan önce tabloları sıfırla ve yeniden oluştur
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        
    TestSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False)
    
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
            
    # Test bitiminde tabloları temizle ve motoru kapat
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()

@pytest.fixture
async def client(db: AsyncSession):
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    
    if not hasattr(app.state, "store") or app.state.store is None:
        embeddings = GoogleGenerativeAIEmbeddings(model=settings.embed_model)
        app.state.store = get_pgvector_store(embeddings)

    if hasattr(app.state, "limiter"):
        app.state.limiter.enabled = False
        
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
        
    app.dependency_overrides.clear()

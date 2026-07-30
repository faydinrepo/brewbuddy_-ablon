# BrewBuddy — Ödev 4: Prod-Grade Backend + Kalıcılık (Postgres) (intern için)

Bu ödev **task3.md'nin üstüne** biner. T7–T13 bitmiş ve verify geçmiş olmalı.
Görevleri **sırayla** yap: T14 → T15 → T16 → T17 → T18 → T19 → T20
(→ T21, T22 opsiyonel). Bir görevi verify etmeden sonrakine geçme.

Her görevde: **Öğren** · **Adımlar** · **Çalıştır** · **Kabul** · **Takılırsan** · **Commit**.

Kilitli stack: **Gemini (`gemini-3.1-flash-lite`) · LangChain · FAISS · FastAPI**.
Bu ödevde **yeni kütüphaneler** izinli, gerekçeleriyle:

| Kütüphane | Niye | Nerede |
|---|---|---|
| `pydantic-settings` | 12-factor config: typed + validate, secret'ı koddan çıkar | runtime (`app/core/config.py`) |
| `sqlalchemy[asyncio]` + `asyncpg` | async ORM + async Postgres sürücüsü | runtime (`app/db/`) |
| `alembic` | schema migration — prod'da elle `CREATE TABLE` yok, versiyonlu şema | dev (migration üretir) |
| `pytest` + `pytest-asyncio` + `httpx` | gerçek test DB'ye karşı integration test | **sadece dev/test** — runtime import etmez |

> **Neden bu ödev var:** Ödev 2'de session'ı bellek-içi `dict`'te tuttuk — task2 bunu
> *"kalıcılık ödev 3/4 konusu, YAGNI şimdi"* diye açıkça işaretledi. Şimdi vakti geldi:
> `uvicorn` restart olunca / çok worker'da hafıza **uçuyor**, kullanıcı bunu **fark
> etmiyor** (sessiz veri kaybı). Ayrıca app hâlâ prototip — config koda gömülü, index
> import-time cache'te, hata yönetimi/health/log/test yok. Bu ödevde backend'i
> **prod-grade**'e çekiyoruz: config → lifecycle → DB → hata/log/health → test.

**İki önemli sınır:**
- **Session'a artık DOKUNUYORUZ.** Ödev 2/3 "session'a dokunma" diyordu; bu ödevin
  konusu tam da o: bellek `dict` → Postgres kalıcılığı.
- **FAISS retrieval'a DOKUNMA.** Chunking/metadata/citation/MMR (T10–T13) davranışı
  aynen korunur. Vektör store'u pgvector'e taşımak **opsiyonel T22** ve Ödev 5 köprüsü.

**Hedef dosya ağacı** (T14'te kuracaksın, sonraki task'ler doldurur):

```
brewbuddy_şablon/
  app/
    __init__.py
    main.py              # FastAPI app + lifespan + exception handler + health (eski api.py)
    core/
      __init__.py
      config.py          # pydantic-settings Settings (eski config.py)
    services/
      __init__.py
      rag.py             # async answer() (eski rag.py)
    db/
      __init__.py
      session.py         # async engine + sessionmaker + get_db DI
      models.py          # Konusma, Tur (ORM)
      repository.py      # session/geçmiş DB fonksiyonları
    api/
      __init__.py
      v1/
        __init__.py
        chat.py          # /v1/chat, /v1/reset router
  migrations/            # alembic (repo'ya girer)
  tests/                 # pytest (T20)
  ingest.py  scrape.py  eval.py  cli.py   # script'ler kökte kalır, import'ları güncellenir
```

---

## T14 — `app/` paket layout'a taşı (**yapısal**) (Özet: Projeyi app/core, app/services, app/db, app/api modüler katmanlarına taşıma)
**Öğren:** Python package/module, import path, `__init__.py`, **iki şapka** (yapısal vs
davranışsal commit ayrı tutulur), preparatory refactoring ("önce zemini temizle, sonra bina").
*(Sonradan Eklenen: app/ modüler paket mimarisi kuruldu [TAMAMLANDI ✅])*

**Sorun:** T7–T13 sonrası ~7 düz dosya (`api.py`, `rag.py`, `config.py`...). Bu ödevde
6+ dosya daha gelecek (db, models, repository, testler). Düz dizin karışır. Önce
**davranış değiştirmeden** paket yapısına taşıyalım, sonra üstüne özellik binelim.

**Adımlar:**
1. Yukarıdaki `app/` ağacını oluştur (`__init__.py`'ler boş dosya).
2. Taşı — **içeriği değiştirme, sadece yerini**:
   - `api.py` → `app/main.py` (endpoint'leri T18'de `app/api/v1/chat.py`'ye ayıracağız; şimdilik `main.py`'de kalsın).
   - `rag.py` → `app/services/rag.py`
   - `config.py` → `app/core/config.py`
3. Import'ları düzelt (her yerde):
   - `from config import ...` → `from app.core.config import ...`
   - `from rag import answer` → `from app.services.rag import answer`
   - Kökteki `ingest.py`, `scrape.py`, `eval.py`, `cli.py` de bu import'ları kullanır — güncelle.
4. `uvicorn api:app` → **`uvicorn app.main:app`**. README'yi güncelle.
5. **⚠ Non-ASCII path tuzağı hâlâ geçerli:** klasör `brewbuddy_şablon` (`ş` var).
   `rag.py`'deki `safe_load_faiss` temp-ASCII yardımcısını **koru**, silme.

> ponytail: bu görevde **tek satır davranış değişmez**. Feature ekleme dürtüsüne karşı
> koy — "madem açtım şunu da düzelteyim" yasak. Yapısal ve davranışsal commit ayrı (§3).

**Çalıştır:**
```
uvicorn app.main:app --reload
python ingest.py     # yeni import'larla çalışıyor mu
python cli.py
```

**Kabul:**
- T7–T13 davranışı **birebir aynı**: `/docs` açılıyor, aynı sorulara aynı cevaplar, `kaynaklar` dönüyor.
- `python ingest.py` / `eval.py` / `cli.py` yeni import'larla patlamadan çalışıyor.
- FAISS `index/` eskisi gibi okunuyor (`ş`-path'te patlamıyor).
- Bu commit'in diff'i **sadece taşıma + import** — mantık satırı yok.

**Takılırsan:**
- `ModuleNotFoundError: No module named 'app'` → kök dizinden çalıştırmıyorsun ya da `__init__.py` eksik.
- `ImportError: cannot import name 'answer'` → import yolu yanlış (`app.services.rag`).
- `RuntimeError ... read_index` → `safe_load_faiss` temp-path'i taşırken bozdun.

**Commit:** `T14: app/ paket layout (yapisal)` — **yalnızca taşıma**.

---

## T15 — Config: `pydantic-settings` (Özet: BaseSettings ile tip güvenli ve açılışta doğrulanan .env yapılandırması)
**Öğren:** 12-factor config, `BaseSettings`, env değişkeni, **typed + startup-validate**,
secret'ı koddan/repodan çıkarma.
*(Sonradan Eklenen: pydantic-settings Settings nesnesi ile type-safe .env yapılandırması [TAMAMLANDI ✅])*

**Sorun:** `config.py` düz modül — `load_dotenv()` + çıplak sabitler. Eksik/yanlış env
sessizce default'a düşer, tip kontrolü yok. Prod'da config **doğrulanmalı**, eksikse
**açılışta patlamalı** (crash early), 3. istekte gizemli hata değil.

**Adımlar:**
1. `pip install pydantic-settings` → `requirements.txt`'ye ekle.
2. `app/core/config.py`:
   ```python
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

   settings = Settings()   # import anında validate → GOOGLE_API_KEY yoksa ValidationError
   ```
3. Koddaki sabitleri `settings.*`'a çevir (`rag.py`, `ingest.py`, `eval.py`).
   `load_dotenv()` çağrısı artık gerekmez — `BaseSettings` `.env`'i kendi okur.

**Çalıştır:** `python -c "from app.core.config import settings; print(settings.llm_model)"`

**Kabul:**
- `.env`'de `GOOGLE_API_KEY` yoksa **net `ValidationError`** (açılışta), sessiz `None` değil.
- `.env` git tarafından **ignored** (task1 T0'dan geliyor — doğrula).
- `settings.chunk_size` vb. eski değerlerle aynı; ingest/eval kırılmadı.

**Takılırsan:**
- Env okunmuyor → yanlış cwd'den çalıştırıyorsun, `env_file=".env"` göreli.
- `extra fields not permitted` → `.env`'de fazladan alan var; `extra="ignore"` koy.

**Commit:** `T15: pydantic-settings config`

---

## T16 — Async'e geç + lifespan + LLM timeout (Özet: async answer, 30s LLM timeout guard ve lifespan state yükleme)
**Öğren:** `async def`, event loop, **"loop'u bloklama" tuzağı**, LangChain `ainvoke`,
FastAPI `lifespan`, `asyncio.wait_for`.
*(Sonradan Eklenen: async answer_stream, 30s LLM timeout (TimeoutError -> 504) ve lifespan state yükleme [TAMAMLANDI ✅])*

**Sorun 1:** `answer()` sync (`chain.invoke`). LLM çağrısı ağ I/O — async'in tam kazanç
yeri (worker LLM'i beklerken başka istek sürer). **Sorun 2:** index `@lru_cache` ile
lazy/global cache'te — import-time sihir yerine açık lifecycle istiyoruz.

**Adımlar:**
1. `app/services/rag.py` → `answer` async:
   ```python
   async def answer(soru, gecmis=None, kaynak=None):
       ...
       res = await asyncio.wait_for(chain.ainvoke({...}), timeout=settings.llm_timeout_sn)
   ```
   `ChatGoogleGenerativeAI`, embeddings ve FAISS retriever `ainvoke` zincirini uçtan uca
   async yürütür — threadpool hack'i **gerekmez**.
2. **LLM timeout:** `asyncio.wait_for(..., timeout=settings.llm_timeout_sn)` → Gemini
   asılırsa `TimeoutError` fırlar (T18'de 504'e maplenecek).
   > ponytail: tek satır guard. Asılı upstream tüm isteği sonsuza kadar dondurmasın.
3. Index yüklemeyi `@lru_cache`'ten **lifespan**'e taşı:
   ```python
   # app/main.py
   from contextlib import asynccontextmanager

   @asynccontextmanager
   async def lifespan(app):
       app.state.store = safe_load_faiss(INDEX_DIR, embeddings)   # bir kez, startup'ta
       yield
       # (T17'de buraya engine.dispose() gelecek)

   app = FastAPI(lifespan=lifespan)
   ```
   `answer()` store'u `app.state`'ten alsın (retriever/model per-call kalır — `kaynak`
   filtresine göre değişiyor, ucuz). `get_vector_store` + `@lru_cache` silinir.
4. Endpoint'ler `async def`, `await answer(...)`.

**Çalıştır:** `uvicorn app.main:app --reload` → `/chat` (aynı sorular).

**Kabul:**
- `/chat` async çalışıyor, cevaplar T13'le aynı.
- Startup log'unda index **bir kez** yükleniyor (her istekte değil).
- (Ders) Endpoint'e geçici `time.sleep(5)` (sync!) koy, 2 eşzamanlı istek at → ikisi de
  bekliyor (loop bloklandı). Sonra sil — **"neden async / loop'u bloklama"** dersi.

**Takılırsan:**
- "async endpoint dondu, tüm istekler bekliyor" → içeride **sync bloklayan** çağrı var
  (`time.sleep`, sync `invoke`, ileride sync DB). `ainvoke` kullan.
- `RuntimeError: no running event loop` → endpoint içinde `asyncio.run(...)` çağırma; zaten loop'tasın.
- `TimeoutError` sürekli → `llm_timeout_sn` çok küçük ya da ağ yavaş.

**Commit:** `T16: async rag + lifespan + llm timeout`

---

## T17 — DB katmanı: SQLAlchemy (async) + Alembic (Özet: PostgreSQL ORM modelleri, asyncpg oturum yönetimi ve Alembic migrasyonu)
**Öğren:** async engine, `async_sessionmaker`, dependency injection (`Depends`),
declarative model, `pool_pre_ping`, migration.
*(Sonradan Eklenen: PostgreSQL konusmalar, turlar, kullanicilar ve telemetri tabloları, Alembic a3f2c19d4e77 migrasyonu, Bcrypt + JWT Yetkilendirme [TAMAMLANDI ✅])*

Amaç: Postgres'e bağlan, ORM modellerini ve `get_db` bağımlılığını kur, tabloları
Alembic ile üret. Bu görevde **iş mantığı yok** — sadece DB iskeleti (T18 kullanacak).

**Adımlar:**
1. **Yerel Postgres kur** (senin seçimin):
   - postgresql.org → **PostgreSQL 16** installer. Servis çalışıyor, port **5432**.
   - pgAdmin ile iki database oluştur: **`brewbuddy`** (prod) ve **`brewbuddy_test`** (T20 testleri için).
   - `.env`'e: `DATABASE_URL=postgresql+asyncpg://postgres:<parolan>@localhost:5432/brewbuddy`
2. `pip install "sqlalchemy[asyncio]" asyncpg alembic` → `requirements.txt`.
3. `app/db/session.py`:
   ```python
   from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
   from app.core.config import settings

   engine = create_async_engine(settings.database_url, pool_pre_ping=True, pool_size=5, max_overflow=10)
   SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

   async def get_db():
       async with SessionLocal() as db:
           try:
               yield db
               await db.commit()
           except Exception:
               await db.rollback()   # ← hata anında yarım state kalmaz (§5 rollback gate)
               raise
   ```
   > ponytail: `pool_pre_ping=True` bayat bağlantıyı yakalar; `expire_on_commit=False`
   > async'te commit-sonrası attribute erişim tuzağını (`MissingGreenlet`) keser.
4. `app/db/models.py`:
   ```python
   class Base(DeclarativeBase): ...

   class Konusma(Base):                     # bir session
       __tablename__ = "konusmalar"
       id: Mapped[str] = mapped_column(primary_key=True)          # uuid str
       son_erisim: Mapped[datetime]

   class Tur(Base):                         # bir soru-cevap
       __tablename__ = "turlar"
       id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
       konusma_id: Mapped[str] = mapped_column(ForeignKey("konusmalar.id", ondelete="CASCADE"))
       soru: Mapped[str]; cevap: Mapped[str]
       olusturuldu: Mapped[datetime]
   ```
5. Alembic:
   - `alembic init migrations` → `migrations/env.py`'yi **async** + `target_metadata =
     Base.metadata` + `settings.database_url`'e bağla (modelleri import et ki autogenerate görsün).
   - `alembic revision --autogenerate -m "konusma+tur"` → `alembic upgrade head`.
6. Lifespan'e shutdown ekle: `yield` sonrası `await engine.dispose()`.

**Çalıştır:**
```
alembic upgrade head          # tabloları kurar
python -c "import asyncio; from app.db.session import engine; from sqlalchemy import text; \
  asyncio.run((lambda: (async ...))())"   # veya küçük bir SELECT 1 scripti
```

**Kabul:**
- pgAdmin'de `brewbuddy` içinde `konusmalar` + `turlar` tabloları görünüyor.
- `alembic upgrade head` ikinci kez çalışınca patlamıyor (idempotent, "already at head").
- `SELECT 1` async bağlanıp dönüyor.
- `migrations/` klasörü repo'ya giriyor (schema tarihçesi).

**Takılırsan:**
- `connection refused` / `password authentication failed` → servis kapalı, parola/port yanlış, `+asyncpg` sürücüsü eksik.
- `alembic autogenerate` boş migration üretti → `target_metadata` bağlanmamış ya da modeller `env.py`'de import edilmemiş.
- `MissingGreenlet` → sync bağlamda async attribute'a erişiyorsun; `async with`/`await` kullan.

**Commit:** `T17: db katmani (sqlalchemy async + alembic)`

---

## T18 — Session store → Postgres (bellek `dict`'i öldür) (Özet: In-memory SESSIONS yerine PostgreSQL konusmalar ve turlar tabloları)
**Öğren:** neden in-memory prod'da kırık (restart, çok worker), repository deseni,
kalıcılık, FK + `ON DELETE CASCADE`, transaction sınırı.
*(Sonradan Eklenen: PostgreSQL tabanlı kalıcı sohbet hafızası, kullanici_id oturum izolasyonu ve N+1 sorgu optimizasyonlu repository katmanı [TAMAMLANDI ✅])*

**Sorun:** `app/main.py`'deki `SESSIONS` dict process'e bağlı — restart'ta uçar, çok
worker'da her worker ayrı hafıza tutar (kullanıcı bir turda hatırlar, sonraki turda unutur).

**Adımlar:**
1. `app/db/repository.py` — async fonksiyonlar (SQL burada, endpoint temiz kalır):
   - `async def gecmis_getir(db, sid) -> list[tuple[str, str]]`:
     son `settings.max_history` tur → `ORDER BY olusturuldu DESC LIMIT n`, sonra kronolojik sıraya ters çevir.
   - `async def tur_ekle(db, sid, soru, cevap)`: konuşma yoksa oluştur; `son_erisim=now`; tur insert.
   - `async def ttl_uygula(db, sid)`: `now - son_erisim > settings.session_ttl_sn` ise o konuşmanın turlarını sil.
     > ponytail: erişimde kontrol, arka planda cron/temizleyici yok — ödev için yeterli.
   - `async def sifirla(db, sid)`: `DELETE FROM konusmalar WHERE id=sid` (CASCADE turları siler).
     Yoksa no-op — DELETE zaten idempotent, `KeyError` yeme.
2. `app/api/v1/chat.py`'de (endpoint'leri buraya taşı, `main.py` router include etsin):
   - `SESSIONS` dict'i **sil**.
   - `/chat` ve `/reset` → `db: AsyncSession = Depends(get_db)` alsın, repository'yi kullansın.
   - `session_id` yoksa `uuid.uuid4()` üret (eski davranış).
3. `ChatIn.soru` → `Field(max_length=settings.soru_max_len)` (T15 fold-in: trust-boundary guard).

**Çalıştır:**
```
# 1) iki tur konuş
curl ... /v1/chat  {"soru": "A123 siparişim nerede?"}          # -> session_id al
curl ... /v1/chat  {"soru": "peki ne zaman gelir?", "session_id": "<id>"}
# 2) uvicorn'u KAPAT-AÇ
# 3) aynı id ile takip sorusu
curl ... /v1/chat  {"soru": "peki ne zaman gelir?", "session_id": "<id>"}
```

**Kabul:**
- **Restart sonrası geçmiş DURUYOR** — 3. adım hâlâ A123 bağlamıyla cevaplıyor.
  (Ödev 2'de bu uçuyordu; **bu ödevin can alıcı kanıtı**.)
- `/reset` sonrası aynı takip sorusu → artık hatırlamıyor; **olmayan** id'de 500 yok.
- Max history: 6. tur eklenince prompt'a **son 5** giriyor (DB'de hepsi durur, prompt'a son N).
- TTL: `session_ttl_sn`'i geçici küçült (ör. 5), bekle, sor → geçmiş sıfırlanmış.

**Takılırsan:**
- Restart'ta geçmiş yine uçuyor → hâlâ `app.state`/dict'te tutuyorsun, DB'ye yazmıyorsun.
- `MissingGreenlet` / lazy-load → ilişkiyi doğrudan sorgula ya da `selectinload`.
- `ForeignKeyViolation` → konuşma satırı yokken tur insert ediyorsun (önce `tur_ekle` konuşmayı açsın).

**Commit:** `T18: session store -> postgres`

---

## T19 — Hata yönetimi + logging + health (Özet: X-Request-ID middleware, /health & /ready probes, slowapi Rate Limit 8/min, Admin telemetri kapısı)
**Öğren:** exception handler, **doğru HTTP status**, gözlemlenebilirlik (structured log),
liveness vs readiness, CORS, API versioning (`/v1`).
*(Sonradan Eklenen: X-Request-ID middleware, /health & /ready probes, slowapi 8/min Rate Limiting (güvenli origin'ler), GET /v1/admin/telemetry ve POST /v1/admin/ingest (Path Traversal filtreli & yetkili) kapıları [TAMAMLANDI ✅])*

**Sorun:** Şu an her hata ya 500 ya da ham traceback. Prod'da: doğru status kodu, temiz
hata gövdesi, izlenebilir log, ve "ayakta mıyım / hazır mıyım" ayrımı gerekir.

**Adımlar:**
1. **Versioning:** endpoint'ler `APIRouter(prefix="/v1")` altında; `main.py` include eder.
2. **Exception handler'lar** (`app/main.py`):
   - `TimeoutError` (T16 LLM) → **504** + `{"hata": "yanıt zaman aşımına uğradı"}`.
   - DB bağlantı hatası (`OperationalError`) → **503**.
   - Beklenmeyen → **500** + typed gövde + `istek_id`. (Pydantic doğrulama zaten **422**.)
3. **Structured logging:** stdlib `logging` yapılandır (format + level). Request-id
   middleware: her isteğe `uuid` ver, `X-Request-ID` header + log satırına bas.
   > ponytail: stdlib `logging` yeter. `loguru`/`structlog` dependency ekleme.
4. **CORS:** `CORSMiddleware` (`allow_origins` config'ten) — frontend çağıracaksa standart.
5. **Health:**
   - `GET /health` → `{"durum": "ok"}` (liveness — DB'ye bakmaz, "process ayakta mı").
   - `GET /ready` → `SELECT 1` + `app.state.store` yüklü mü → ok / **503** (readiness).

**Kabul:**
- LLM timeout → **504** (500 değil); Pydantic hata → **422**.
- Postgres servisini durdur → `/ready` **503**, `/health` **200** (ayrımı görüyorsun).
- Bilinmeyen session'da `/v1/reset` → **200** (idempotent).
- Her log satırında `istek_id` var.

**Takılırsan:**
- Handler tetiklenmiyor → yanlış exception tipi ya da `app.add_exception_handler` unutulmuş.
- CORS preflight fail → `allow_methods` / `allow_headers` eksik.
- `/ready` DB down'da 503 dönmüyor → `SELECT 1`'i `try/except`'e sarıp durum üretmemişsin.

**Commit:** `T19: hata + logging + health`

---

## T20 — Testler: pytest + gerçek test DB (integration) (Özet: pytest ve httpx AsyncClient ile brewbuddy_test veritabanı entegrasyon testleri 10/10)
**Öğren:** integration test, **test DB izolasyonu**, async test client, fixture, regression.
*(Sonradan Eklenen: pytest ve httpx AsyncClient ile brewbuddy_test entegrasyon ve test_rrf unit testleri 11/11 %100 geçti [TAMAMLANDI ✅])*

**Neden:** Ödev 1–3'te tüm verify **elle**. Config/DB/session yolunu mebbur test etmek
kırılgan. "Restart sonrası geçmiş duruyor mu?" gibi kritik davranış **otomatik**
kanıtlanmalı — sonra bir değişiklik bozarsa test yakalar.

**Adımlar:**
1. `pip install pytest pytest-asyncio httpx` → `requirements.txt` (dev).
2. `tests/conftest.py`:
   - **`brewbuddy_test`** DB'ye bağlı ayrı engine fixture (prod `brewbuddy`'ye dokunma).
   - Her testte tabloları `create_all` / `drop_all` (ya da transaction rollback) — izolasyon.
   - App'in `get_db`'sini test session'a bağla: `app.dependency_overrides[get_db] = ...`.
   - `httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test")` fixture.
   - `pyproject.toml`/`pytest.ini`: `asyncio_mode = auto`.
3. Testler:
   - `tests/test_chat.py`: `/v1/chat` → `cevap` + `session_id` döner, `kaynaklar` var.
   - `tests/test_session_persist.py`: tur ekle → **yeni client / DB'den taze oku** → geçmiş duruyor (restart senaryosu).
   - `tests/test_reset.py`: reset sonrası unutuyor; **olmayan** id → 200.
   - `tests/test_ttl.py`: `son_erisim`'i eskit → geçmiş sıfırlanıyor.

**Çalıştır:** `pytest -q`

**Kabul:**
- `pytest` **yeşil**.
- Testler **gerçek** `brewbuddy_test` Postgres'ine vuruyor (mock-on-mock değil).
- `test_session_persist` restart/persist senaryosunu kanıtlıyor.
- Prod DB (`brewbuddy`) testlerden **etkilenmiyor** (ayrı DB).

**Takılırsan:**
- Testler prod DB'yi kirletiyor → `dependency_overrides` / ayrı DB bağlamamışsın.
- `RuntimeError: event loop` → `asyncio_mode=auto` yok ya da fixture scope yanlış.
- Testler birbirini kirletiyor (flaky) → tablo temizliği/rollback eksik (§6: shared state).

**Commit:** `T20: integration testler`

---

## T21 — (opsiyonel) Streaming (astream → SSE) — *T20'siz yapma* (Özet: POST /v1/chat/stream ile Server-Sent Events canlı token akışı)
**Öğren:** streaming response, Server-Sent Events, LangChain `astream`, TTFB/UX.
*(Sonradan Eklenen: SSE /v1/chat/stream canlı akış ve kelime kelime yanıt üretimi [TAMAMLANDI ✅])*

**Sorun:** `/v1/chat` tüm cevabı bekletip tek seferde döner. Chatbot'ta kullanıcı
token-token akış bekler (ChatGPT hissi). Async zaten var → `astream` doğal gelir.

**Adımlar:**
1. `app/api/v1/chat.py`: `POST /v1/chat/stream` → `StreamingResponse(..., media_type="text/event-stream")`.
   Sadece **cevap** dalını akıt (dict değil): `prompt | model | StrOutputParser()` üzerinden
   `async for tok in chain.astream(payload): yield f"data: {tok}\n\n"`.
2. Akış **bitince** tam metni `tur_ekle` ile DB'ye yaz (yarım cevap yazma).
3. Citation'lar akışta zor — akış sonunda tek `data:` event'i olarak gönder ya da bu endpoint'te atla.

**Kabul:**
- `curl -N .../v1/chat/stream` → cevap **parça parça** geliyor (tek blok değil).
- Akış bittiğinde geçmişe **tam** cevap yazılmış (sonraki tur bağlamı doğru).

**Takılırsan:**
- Hepsi tek seferde geliyor → `ainvoke` kullanmışsın; `astream` olmalı. Ya da proxy/buffering.
- Geçmişe yarım cevap → akış tamamlanmadan yazmışsın.

**Commit:** `T21: streaming (SSE)`

---

## T22 — (opsiyonel) pgvector'e taşıma — Ödev 5 köprüsü — *T20'siz yapma* (Özet: FAISS yerine PostgreSQL pgvector eklentisi ve RRF hibrit arama)
**Öğren:** pgvector extension, `langchain_postgres` PGVector, tek-store mimarisi.
*(Sonradan Eklenen: PGVector vektör veritabanı taşınması ve RRF hibrit arama entegrasyonu [TAMAMLANDI ✅])*

**Fikir:** Session artık Postgres'te. Vektör store'u da Postgres'e alırsan **tek DB**:
session + embedding. FAISS `index/` dosyası ve `ş`-path tuzağı emekliye ayrılır.

**Adımlar:**
1. pgAdmin: `CREATE EXTENSION IF NOT EXISTS vector;` (`brewbuddy` DB'sinde).
   `pip install langchain-postgres pgvector`.
2. `ingest.py`: FAISS yerine
   `PGVector.from_documents(parcalar, embeddings, connection=settings.database_url, collection_name="brewbuddy")`.
3. `app/services/rag.py`: retriever `PGVector(...).as_retriever(...)`. Metadata filtresi
   (T10) + MMR (T13) PGVector'de de **aynı davranmalı**.
4. FAISS `safe_load_faiss` + `index/` kaldırılır.

**Kabul:**
- `eval.py` (T12) PGVector retriever'la çalışıyor; Recall skoru FAISS'e **yakın/eşit**
  (`eval-sonuclari.md`'ye `pgvector` satırı düşüyor).
- `index/` silinince patlamıyor (artık DB'den okuyor).

**Takılırsan:**
- `type "vector" does not exist` → extension kurulmadı.
- Arama yavaş → vektör index (ivfflat/hnsw) yok.
- **Opsiyonel:** skoru bozarsa **geri al ve öyle yaz** — negatif sonuç da sonuçtur (§T13 ruhu).

**Commit:** `T22: pgvector migration`

---

## Teslim
Her görev için: **çalışan kod** + **verify çıktısı** + **commit**. Commit geçmişi
T14 → T20 (+ T21/T22) sırayla görünmeli. **T14 sadece yapısal** — davranışsal commit'lerle karıştırma.

İki ayrı takip dosyası (task3'ten devam):
- `takip/ILERLEME.md` — **anlatı**: hangi görev bitti, ne öğrendin, hangi karar niye alındı.
- `takip/eval-sonuclari.md` — **ham log**: (T22 yaparsan) pgvector satırı buraya düşer.

## Kurallar
- Kilitli stack (Gemini/LangChain/FAISS/FastAPI) korunur; eklenenler yukarıdaki tabloda.
- **FAISS retrieval'a dokunma** (T22 hariç, o da opsiyonel). T10–T13 davranışı korunur.
- **Session'a dokunmak serbest** — bu ödevin konusu kalıcılık.
- Secret koddan çıkar: `.env` git-ignored. `.gitignore`'a ekle: `__pycache__/`, `.pytest_cache/`.
  `index/` zaten ignored (T8). **`migrations/` repo'ya girer** (schema tarihçesi).
- `pytest`/`httpx`/`asyncpg` sadece dev/test — mock-on-mock kurma, gerçek `brewbuddy_test` DB'ye vur.
- Takıldığında sessizce rastgele seçme: hangi adım, ne yazdın, **tam hata** — yaz, sor.

## İleri (bu ödevde YOK, bilmen için)
- **pgvector** (T22 opsiyonel / Ödev 5) · **auth + rate-limit** (kendi ödevi: API-key → JWT/OAuth)
- **Docker Compose + CI** (reproducible env, otomatik test) · **Prometheus/OpenTelemetry** (metrics/trace)
- **tenacity retry** (transient DB/LLM hatasında backoff — §5) · **connection-pool tuning / read-replica**

**Kural:** bunların hiçbiri "lazım olur" diye eklenmez — gerçek bir ölçüm/ihtiyaç
göstermeden değil (ölçmeden optimize = hisle kod yazmak).

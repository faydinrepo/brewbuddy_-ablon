# Proje İlerleme Raporu (Task 4: Prod-Grade Backend + Kalıcılık)

> Bu rapor `docs/tasks/task4.md`'nin görev numaralandırmasını (T14 → T22) birebir takip eder.
> **Anlatı** dosyasıdır: hangi görev bitti, ne öğrenildi, hangi karar niye alındı.

## 1. Tamamlanan Görevler ve Tarihçe

### T14 — `app/` Paket Layout (yapısal)
* **Yapılanlar:** Tekil script yapısından (`api.py`, `rag.py`, `config.py`) modüler `app/` paketine taşındı: `app/main.py`, `app/services/rag.py`, `app/core/config.py`, `app/db/`, `app/api/v1/`. Import yolları ve `uvicorn app.main:app` güncellendi.
* **Öğrenilenler:** Yapısal (taşıma) ve davranışsal (feature) commit'lerin ayrı tutulması — "önce zemini temizle, sonra bina" (preparatory refactoring). Tek satır davranış değişmedi.

### T15 — `pydantic-settings` Konfigürasyonu
* **Yapılanlar:** `app/core/config.py` içinde `BaseSettings` ile tip güvenli `Settings` sınıfı; `.env`'i kendi okuyor, `load_dotenv()` kaldırıldı. `google_api_key` zorunlu.
* **Öğrenilenler:** 12-factor config. Eksik/yanlış env sessizce default'a düşmek yerine **açılışta `ValidationError`** ile patlıyor (crash early), 3. istekte gizemli hata değil.

### T16 — Async RAG + Lifespan + LLM Timeout
* **Yapılanlar:** `answer()` `async/await`'e geçti (`chain.ainvoke`). Vektör deposu `lifespan` ile açılışta **bir kez** `app.state.store`'a yüklendi (`@lru_cache` sihri kaldırıldı). `asyncio.wait_for(..., timeout=settings.llm_timeout_sn)` ile 30sn LLM zaman aşımı eklendi.
* **Öğrenilenler:** Event loop'u bloklamama, FastAPI lifespan yaşam döngüsü, async I/O kazancı (worker LLM'i beklerken başka istek sürer).

### T17 — DB Katmanı: SQLAlchemy (async) + Alembic
* **Yapılanlar:** `app/db/session.py` — async engine (`pool_pre_ping`, `expire_on_commit=False`) + `get_db` DI (commit/rollback gate). `app/db/models.py` — `Konusma` ve `Tur` ORM modelleri (`ON DELETE CASCADE`). Alembic ile versiyonlu şema.
* **Öğrenilenler:** async engine/sessionmaker, DI ile bağlantı yönetimi, `MissingGreenlet` tuzağı, migration ile schema tarihçesi.

### T18 — Session Store → PostgreSQL (bellek `dict`'i öldür)
* **Yapılanlar:** Process'e bağlı `SESSIONS` dict kaldırıldı. `app/db/repository.py`: `gecmis_getir` (son `max_history` tur, kronolojik), `tur_ekle` (konuşma yoksa aç), `ttl_uygula` (erişimde TTL), `sifirla` (idempotent DELETE, CASCADE). `ChatIn.soru`'ya `max_length` trust-boundary guard'ı eklendi.
* **Öğrenilenler:** In-memory'nin prod'da neden kırık olduğu (restart/çok worker → sessiz veri kaybı). **Bu ödevin can alıcı kanıtı:** restart sonrası geçmiş DURUYOR.

### T19 — Hata Yönetimi + Logging + Health
* **Yapılanlar:** `app/main.py`'ye task4.md T19'un tamamı eklendi:
  * **Exception handler'lar:** `TimeoutError` → **504**, `OperationalError` → **503**, beklenmeyen → **500** + `istek_id` (Pydantic doğrulama zaten 422).
  * **Structured logging:** stdlib `logging` + `istek_id` middleware — her isteğe `uuid`, `X-Request-ID` header + log satırı.
  * **CORS:** `CORSMiddleware`, `allow_origins` config'ten (`settings.cors_origins`).
  * **Health:** `GET /health` (liveness, DB'ye bakmaz) + `GET /ready` (readiness: `SELECT 1` + `app.state.store` yüklü mü → ok / 503).
* **Karar (§5):** RAG içindeki `except Exception` fallback'i korundu (AI/bağlantı hatasında zarif 200), **ancak `TimeoutError` artık yutulmuyor** — propagate edip 504 handler'a maplenmesi için `rag.answer` içinde re-raise edildi. Silent fallback yalnızca gerçekten kurtarılabilir hatalarda.
* **Öğrenilenler:** Doğru HTTP status kodu, gözlemlenebilirlik (izlenebilir `istek_id`), liveness vs readiness ayrımı, API versioning (`/v1`).
* **Not:** `ChatOut` / `KaynakItem` structured response model'i (önceki commit geçmişinde "T19: structured output" olarak etiketlenmişti) API kontratının bir parçası olarak korunuyor; task4.md'deki T19 kapsamı (hata/log/health) bu görevle kapatıldı.

### T20 — Entegrasyon Testleri (pytest-asyncio + httpx)
* **Yapılanlar:** `pytest.ini` (`asyncio_mode=auto`), `tests/conftest.py` (ayrı `brewbuddy_test` DB engine + `create_all`/`drop_all` izolasyonu + `dependency_overrides[get_db]` + `AsyncClient`/`ASGITransport`), `tests/test_chat.py` (chat, geçmiş, reset, olmayan-id, stream). T19 için `/health`, `/ready`, `X-Request-ID` testleri eklendi.
* **Öğrenilenler:** Gerçek test DB'sine karşı integration test (mock-on-mock değil), test izolasyonu, prod DB'ye dokunmama.

### T21 — Streaming (astream → SSE)
* **Yapılanlar:** `POST /v1/chat/stream` + `answer_stream` generator (`chain.astream`). Kelime kelime SSE akışı; akış **bitince** tam metin `tur_ekle` ile DB'ye yazılıyor (yarım cevap yazılmıyor).
* **Öğrenilenler:** Server-Sent Events, `StreamingResponse`, TTFB/UX.

### T22 — pgvector Migration (Tek Veritabanı Mimarisi)
* **Yapılanlar:** PostgreSQL `vector` eklentisi; `ingest.py`, `rag.py`, `main.py`, `eval.py` `langchain_postgres.PGVector`'e geçti. Metadata filtresi (T10) + MMR (T13) davranışı korundu. FAISS `index/` bağımlılığı emekliye ayrıldı.
* **Öğrenilenler:** Tek DB (session + embedding) mimarisi, `PGVector` retriever, `postgresql+asyncpg` ↔ `postgresql+psycopg` sürücü ayrımı.

---

## 2. Kararlar ve Gerekçeleri
1. **In-Memory dict silinmesi (T18):** Restart/çok worker'da geçmiş uçuyordu → PostgreSQL `konusmalar` + `turlar` tabloları.
2. **TimeoutError propagate (T19):** Zaman aşımı zarif fallback ile 200 dönmek yerine 504 üretiyor — asılı upstream tüm isteği maskeleyip sessizce başarısızmış gibi davranmasın (§5).
3. **Liveness vs readiness ayrımı (T19):** `/health` process ayakta mı (DB'ye bakmaz), `/ready` bağımlılıklar hazır mı (`SELECT 1` + store) — Postgres düşünce `/ready` 503, `/health` 200.
4. **Test DB ayrımı (T20):** Gerçek verileri korumak için testler `brewbuddy_test`'te.
5. **pgvector dönüşümü (T22):** Vektör deposu + sohbet geçmişi aynı DB'de → FAISS `index/` disk bağımlılığı kaldırıldı.

## 3. Açık Notlar
* **Doğrulama:** T19'un eklenen kodu (`app/main.py`, `config.py`, `rag.py`, testler) `py_compile` ile syntax doğrulandı. Tam `pytest` çalıştırması yerel `brewbuddy_test` Postgres + Gemini API gerektirir; DB ayağa kalkınca `pytest -q` ile `/health`, `/ready`, `X-Request-ID` testleri yeşil beklenir.
* **requirements.txt:** `langchain-postgres` + `pgvector` (T22) ile aktif `.venv` içeriği `requirements.txt`'deki sürümlerle birebir örtüşmüyor — ayrı bir bağımlılık senkron adımı gerekebilir (bu commit'in kapsamı dışı, gözlem olarak not).

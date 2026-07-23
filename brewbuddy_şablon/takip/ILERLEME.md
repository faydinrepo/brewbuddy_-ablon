# Proje İlerleme Raporu (Task 4: Ömür Boyu Kalıcı Hafıza & Async Mimari)

## 1. Tamamlanan Görevler ve Tarihçe

### T14 — Paket Yapısı (`app/` Layout)
* **Yapılanlar:** Proje tekil script yapısından modüler `app/` paket düzenine taşındı (`app/main.py`, `app/services/rag.py`, `app/core/config.py`).
* **Öğrenilenler:** Büyük projelerde kod organizasyonunun önemi ve bağımlılıkların ayrıştırılması.

### T15 — Pydantic-Settings Konfigürasyonu
* **Yapılanlar:** `app/core/config.py` içerisinde `BaseSettings` kullanılarak tip güvenli ayar sınıfı oluşturuldu. `.env` entegrasyonu sağlandı.
* **Öğrenilenler:** Eksik ortam değişkenlerinin uygulama başlatılırken anında tespit edilmesi (`Early Failure`).

### T16 — Asenkron RAG, Lifespan ve LLM Timeout
* **Yapılanlar:** RAG fonksiyonları `async/await` mimarisine geçirildi. `lifespan` kullanılarak vektör deposu sunucu açılışında 1 kez hafızaya yüklendi. 30sn LLM zaman aşımı (`wait_for`) eklendi.
* **Öğrenilenler:** FastAPI lifespan döngüsü ve asenkron I/O performans avantajları.

### T17 — Asenkron SQLAlchemy (asyncpg) & Alembic Katmanı
* **Yapılanlar:** `app/db/session.py` ile async engine ve `get_db()` dependency generator oluşturuldu. `Konusma` ve `Tur` ORM modelleri yazıldı (`CASCADE` ilişkili). Alembic migrasyonları kuruldu.
* **Öğrenilenler:** SQLAlchemy asyncpg kullanımı, ORM ilişkileri ve schema versiyon kontrolü.

### T18 — PostgreSQL Async Session Store
* **Yapılanlar:** Bellekteki geçici `SESSIONS` sözlüğü kaldırıldı. Sohbet geçmişi `gecmis_getir`, `tur_ekle`, `ttl_uygula` ve `sifirla` repo fonksiyonları ile PostgreSQL'de kalıcı hale getirildi.
* **Öğrenilenler:** Sunucu yeniden başlatılsa bile kullanıcı hafızasının korunması, Foreign Key ilişki sıralaması.

### T19 — Structured Output & Response Models
* **Yapılanlar:** Pydantic `ChatOut` ve `KaynakItem` şemaları oluşturuldu. `/chat` yanıt kontratı netleştirildi. Fallback exception gate ile 500 hataları önlendi.
* **Öğrenilenler:** API dokümantasyonu (OpenAPI / Swagger) ve güvenli hata yakalama.

### T20 — Otomatik Entegrasyon Testleri (pytest-asyncio + httpx)
* **Yapılanlar:** `pytest.ini`, `tests/conftest.py` ve `tests/test_chat.py` oluşturuldu. `brewbuddy_test` veritabanı üzerinde izole test altyapısı kuruldu.
* **Öğrenilenler:** Test veritabanı izolasyonu, async fixture yönetimi, geriye dönük kırılmaları (regression) otomatik yakalama.

### T21 — Streaming (astream ➔ SSE)
* **Yapılanlar:** `POST /v1/chat/stream` uç noktası ve `answer_stream` generator'ı eklendi. ChatGPT benzeri kelime kelime canlı yanıt akışı sağlandı.
* **Öğrenilenler:** Server-Sent Events (SSE), StreamingResponse ve tamamlanmış cevabı veritabanına kaydetme.

### T22 — pgvector Migration (Tek Veritabanı Mimarisi)
* **Yapılanlar:** PostgreSQL `vector` eklentisi kuruldu. `ingest.py`, `rag.py`, `main.py` ve `eval.py` güncellenerek FAISS `index/` bağımlılığı kaldırıldı. Tüm vektörler PostgreSQL `pgvector` deposuna taşındı.
* **Öğrenilenler:** Tek veritabanı (Single DB) mimarisi, `langchain_postgres.PGVector` kullanımı.

---

## 2. Kararlar ve Karar Gerekçeleri
1. **In-Memory Dict Silinmesi:** Sunucu restartında geçmiş uçtuğu için veriler PostgreSQL `konusmalar` ve `turlar` tablolarına aktarıldı.
2. **Test Veritabanı Ayrımı:** Gerçek verileri korumak amacıyla testler `brewbuddy_test` veritabanında çalıştırıldı.
3. **pgvector Dönüşümü:** Vektör deposu ve sohbet geçmişini aynı veritabanında toplayarak disk bağımlılığı (FAISS `index/` klasörü) kaldırıldı.

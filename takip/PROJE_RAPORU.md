# ☕ BrewBuddy AI — Konsolide Master Proje Raporu & İlerleme Haritası

> Bu döküman, **BrewBuddy AI RAG projesinin sıfırdan son hale kadar inşa edilen tüm görevlerini (T0 - T28)**, mimari diyagramlarını, A/B/C/D yol haritalarını ve kod denetimi sonuçlarını **tek bir düzenli kaynakta** toplar.

---

## 🏗️ 1. Mimari & Sistem Akış Diyagramı (System Architecture)

```text
  ┌──────────────────────────────────────────────────────────┐
  │          👤 Kullanıcı (Web UI / Sesli Komut STT)         │
  └─────────────────────────────┬────────────────────────────┘
                                │
                                ▼
  ┌──────────────────────────────────────────────────────────┐
  │    🔑 Auth & Rate Limiter (Bcrypt / JWT / slowapi 8/dk)  │
  └─────────────────────────────┬────────────────────────────┘
                                │
                                ▼
  ┌──────────────────────────────────────────────────────────┐
  │          🚀 FastAPI Backend (Single-Port 8000)            │
  └─────────────────────────────┬────────────────────────────┘
                                │
                                ▼
  ┌──────────────────────────────────────────────────────────┐
  │      ✍️ Akıllı Sorgu Zenginleştirme (Query Rewriter)     │
  └─────────────────────────────┬────────────────────────────┘
                                │
                                ▼
  ┌──────────────────────────────────────────────────────────┐
  │       🔍 Hibrit Retriever (RRF Rank Fusion top_k=2)      │
  ├─────────────────────────────┬────────────────────────────┤
  │    📚 BM25 Kelime Araması   │ 🐘 PGVector Semantik Arama │
  └─────────────────────────────┴────────────────────────────┘
                                │
                                ▼
  ┌──────────────────────────────────────────────────────────┐
  │       🤖 Gemini LLM 3.1 Flash (gemini-3.1-flash-lite)    │
  └─────────────────────────────┬────────────────────────────┘
                                │
                                ▼
  ┌──────────────────────────────────────────────────────────┐
  │       ⚡ Streaming Cevap & Referans Kaynak Dosyaları      │
  ├─────────────────────────────┬────────────────────────────┤
  │   💾 PostgreSQL Veritabanı  │ 📊 Lokal AI Telemetri UI   │
  └─────────────────────────────┴────────────────────────────┘
```

---

## 📋 2. Mantıksal Sırasına Göre Tüm Görevler (T0 - T28 Master Task List)

### 🔹 ÖDEV 1: Temel RAG Zinciri & API Kurulumu
- **T0 — Ortam Kurulumu & Git:** Virtual environment (`.venv`), `requirements.txt` kilitlenmesi, `.env.example` `GOOGLE_API_KEY` hizalaması ve IDE konfigürasyonları *(TAMAMLANDI ✅)*.
- **T1 — Tek LCEL RAG Zinciri (`rag.py`):** Markdown belgelerinden bağlam çekme, Gemini Embeddings, LCEL RAG zinciri ve *"bu bilgi elimde yok"* guardrail kuralı *(TAMAMLANDI ✅)*.
- **T2 — CLI Komut Satırı (`cli.py`):** Terminal üzerinden canlı soru-cevap döngüsü *(TAMAMLANDI ✅)*.
- **T3 — FastAPI REST API (`api.py`):** `/chat` HTTP POST endpoint'inin Pydantic şemalarına bağlanması *(TAMAMLANDI ✅)*.

---

### 🔹 ÖDEV 2: Konuşma Hafızası & Session Yönetimi
- **T4 — Session Store:** UUID tabanlı `session_id` üretimi ve oturum yönetimi *(TAMAMLANDI ✅)*.
- **T5 — History-Aware Chat:** Takip sorularının geçmiş bağlamına bağlanması ve `akilli_sorgu_hazirla` ile 3 saniyelik LLM hızlandırma optimizasyonu *(TAMAMLANDI ✅)*.
- **T6 — Session Hijyeni & Sıfırlama:** `POST /v1/reset` endpoint'i, TTL zaman aşımı takibi ve ön yüzde **Thanos Toza Dönüşme** sohbet silme animasyonu *(TAMAMLANDI ✅)*.

---

### 🔹 ÖDEV 3: Gerçek Veri Scraping & Hibrit RAG Arama
- **T7 — Gerçek Veri Scraping (`scrape.py`):** Philips EP5547/90 5500 Serisi LatteGo Türkçe kullanım kılavuzu, ürün özellikleri ve 4000+ Trendyol kullanıcı yorumunun scraping ile toplanması *(TAMAMLANDI ✅)*.
- **T8 & T9 — Kalıcı İndeksleme (`ingest.py`):** YAML Frontmatter ayıklama, metin parçalama (Chunking) ve kalıcı vektör indeksi *(TAMAMLANDI ✅)*.
- **T10 — Metadata & Kaynak Filtresi:** Dokümanların `kilavuz`, `urun`, `yorumlar`, `sss` şeklinde etiketlenmesi ve arayüzden filtrelenmesi *(TAMAMLANDI ✅)*.
- **T11 — Citations (Kaynak Gösterme):** Yanıtların altında referans alınan kaynakların renkli badge ve parçacık olarak gösterilmesi *(TAMAMLANDI ✅)*.
- **T12 & T13 — BM25 + PGVector RRF Hibrit Arama:** BM25 anahtar kelime araması ile pgvector semantik aramasının Reciprocal Rank Fusion (RRF) ile birleştirilmesi ve `top_k=2` ile ultra hızlı yanıt üretimi *(TAMAMLANDI ✅)*.

---

### 🔹 ÖDEV 4: Prod-Grade Async Backend & Veritabanı Kalıcılığı
- **T14 — Modüler `app/` Paket Mimarisi:** Kodun `app/core/`, `app/services/`, `app/db/`, `app/api/` katmanlarına ayrılması *(TAMAMLANDI ✅)*.
- **T15 — Pydantic-Settings Yapılandırması:** Type-safe ortam değişkenleri ve açılışta `.env` doğrulaması *(TAMAMLANDI ✅)*.
- **T16 — Async RAG & Lifespan:** `async answer_stream`, 30s LLM zaman aşımı ve event-loop bloklama optimizasyonu *(TAMAMLANDI ✅)*.
- **T17 & T18 — PostgreSQL ORM & Alembic:** `konusmalar`, `turlar`, `kullanicilar`, `telemetri` tabloları, Alembic `a3f2c19d4e77` migrasyonu, Bcrypt şifreleme ve 24 saatlik JWT Yetkilendirme *(TAMAMLANDI ✅)*.
- **T19 — Hata Yönetimi, Logging & Health:** `X-Request-ID` izleme middleware'i, `/health` & `/ready` probları, `slowapi` dakikada 8 istek (`8/min`) rate limit kuralı, `GET /v1/admin/telemetry` ve `POST /v1/admin/ingest` kapıları *(TAMAMLANDI ✅)*.
- **T20 — Entegrasyon Testleri:** `pytest` ile 10/10 testin %100 başarıyla geçmesi *(TAMAMLANDI ✅)*.
- **T21 & T22 — SSE Streaming & PGVector Migration:** `POST /v1/chat/stream` SSE yayını ve veritabanı vektör deposu taşınması *(TAMAMLANDI ✅)*.

---

### 🔹 ÖDEV 5: React Web UI & Dağıtım Altyapısı
- **T23 — Vite + React + TS İskeleti:** Tek-port (`:8000`) entegrasyonu, Vite proxy ve canlı sağlık durumu göstergesi *(TAMAMLANDI ✅)*.
- **T24 — Modern Chat Arayüzü & Sol Menü:** Sol Menü (Sidebar) ile geçmiş sohbet oturumları listesi, Kaydol / Giriş Yap Auth Modalı, Thanos toza dönüşme efekti *(TAMAMLANDI ✅)*.
- **T25 — Kaynak Kartları Badge'leri:** Asistan mesajlarının altında tıklanabilir referans kaynak rozetleri *(TAMAMLANDI ✅)*.
- **T26 — SSE Daktilo Akışı & Markdown Render:** Kelime kelime daktilo akışı, `react-markdown` ile kod blokları, tablolar ve koyu metinlerin şık gösterimi *(TAMAMLANDI ✅)*.
- **T27 — Hata Yönetimi Barları:** HTTP 429 Rate Limit ve HTTP 504 Timeout durumlarda çıkan kırmızı uyarı barları *(TAMAMLANDI ✅)*.
- **T28 — Dağıtım (DevOps & Docker):** Multi-Stage `Dockerfile` ve `docker-compose.yml` ile tek komutta (`docker compose up -d`) canlıya alma altyapısı *(TAMAMLANDI ✅)*.

---

## 🗺️ 3. Yol Haritası Katmanları (A, B, C, D Summary)

- ✅ **A. Temel RAG & Arayüz:** Sidebar, Sesli Komut (STT), Koyu/Açık Tema, 1150px Genişletilmiş Düzen.
- ✅ **B. Yapay Zeka & Gelişmiş RAG:** BM25 + PGVector RRF Hibrit Arama, Akıllı Sorgu Zenginleştirme, Belge Yükleme (PDF/TXT Ingestion).
- ✅ **C. Güvenlik & Performans:** Bcrypt + JWT Yetkilendirme, `slowapi` Rate Limiting (`8/min`), Admin Üye Tablosu, Thanos Sohbet Silme.
- ✅ **D. Dağıtım & İzleme:** Multi-Stage Dockerfile, `docker-compose.yml`, 2-3s Yanıt Süresi Optimizasyonu, **Lokal AI Telemetri & Analitik Dashboard**.

---

## 🚀 4. Çalıştırma & Yayınlama Rehberi

### Tek Satırda Sunucuyu Çalıştırma (PowerShell):
```powershell
cd c:\Users\Furkan\Desktop\Python\brewbuddy_şablon\brewbuddy_şablon ; cmd /c "set PATH=C:\Program Files\nodejs;%PATH% & cd web & npm run build" ; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Canlıya Açma (Ngrok / Localtunnel):
```powershell
# Üyeliksiz Anında Tünel:
npx localtunnel --port 8000

# Ngrok İle Tünel:
C:\Users\Furkan\AppData\Local\Microsoft\WinGet\Packages\Ngrok.Ngrok_Microsoft.Winget.Source_8wekyb3d8bbwe\ngrok.exe http 8000
```

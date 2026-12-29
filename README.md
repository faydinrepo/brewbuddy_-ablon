<div align="center">

# ☕ BrewBuddy AI

**Akıllı Kahve Makinesi Destek Asistanı**
*Hibrit RAG (PGVector + BM25 + RRF), Akıllı Sorgu Zenginleştirme ve Gerçek Zamanlı Streaming*

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/FastAPI-0.139-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React 19" />
  <img src="https://img.shields.io/badge/TypeScript-6-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript 6" />
</p>
<p>
  <img src="https://img.shields.io/badge/PostgreSQL_16-pgvector-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL + pgvector" />
  <img src="https://img.shields.io/badge/Gemini-3.1_Flash_Lite-8E75B2?style=flat-square&logo=googlegemini&logoColor=white" alt="Gemini 3.1 Flash Lite" />
  <img src="https://img.shields.io/badge/LangChain-LCEL-1C3C3C?style=flat-square&logo=langchain&logoColor=white" alt="LangChain LCEL" />
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker Compose" />
</p>

<p>
  <a href="#özellikler">Özellikler</a> ·
  <a href="#sistem-mimarisi">Mimari</a> ·
  <a href="#teknoloji-yığını">Teknoloji Yığını</a> ·
  <a href="#kurulum-ve-çalıştırma">Kurulum</a> ·
  <a href="#api-uç-noktaları">API</a> ·
  <a href="#proje-yapısı">Proje Yapısı</a> ·
  <a href="#testler-ve-değerlendirme">Test & Değerlendirme</a>
</p>

</div>

---

**BrewBuddy AI**, kahve makinesi kullanım kılavuzları, ürün bilgileri, SSS içerikleri ve kullanıcı yorumları üzerinde **Hibrit RAG (PGVector + BM25)** mimarisiyle çalışan uçtan uca bir yapay zeka destek asistanıdır. Kimlik doğrulama, hız sınırlama, sesli iletişim, dinamik belge yükleme, lokal telemetri paneli ve tek portlu Docker dağıtımı ile üretim seviyesinde tasarlanmıştır.

## Özellikler

| Özellik | Açıklama |
| :--- | :--- |
| **Hibrit RAG + RRF (`k=60`)** | PGVector semantik arama ve BM25 anahtar kelime aramasını paralel çalıştırıp **Reciprocal Rank Fusion (RRF)** ile birleştirir; `top_k=2` ile düşük gecikmeli ve odaklı bağlam üretir. |
| **Akıllı Sorgu Zenginleştirme** | Kısa veya belirsiz soruları teknik arama sorgusuna dönüştürür. Hata kodları (`E01`–`E08`) ve ilk tur kısa sorularında ek LLM çağrısını atlayarak **2–3 saniyede** yanıt verir. |
| **SSE Streaming ve Kaynak Atfı** | `/v1/chat/stream` üzerinden kelime kelime gerçek zamanlı yanıt akışı, kategori filtreleme ve renkli kaynak rozetleri (`kilavuz`, `sss`, `urun`, `yorumlar`) sunar. |
| **Sesli İletişim (STT)** | Tarayıcıdan mikrofon kaydı (`MediaRecorder`) alıp sunucu tarafında **Gemini 2.5 Flash** (`POST /v1/transcribe`) ile yüksek doğruluklu Türkçe metne çevirir. |
| **Modern Web Arayüzü** | Glassmorphism tasarım, Karanlık / Aydınlık tema, Markdown yanıt işleme, oturum geçmişi kenar çubuğu ve sohbet silerken **Thanos toza dönüşme animasyonu** içerir. |
| **Admin ve Telemetri Paneli** | Dinamik belge yükleme (`PDF`, `MD`, `TXT` → PGVector + canlı BM25 yenileme), kayıtlı üyeler tablosu ve **Lokal AI Telemetri Dashboard** (toplam sorgu, ortalama süre `ms`, sorgu dönüşümleri). |
| **Güvenlik ve Dayanıklılık** | **PyJWT** (`HS256`, 24 saat) + **Bcrypt**, `slowapi` rate limiting (`8/dk`), `X-Request-ID` izleme, 30 sn LLM zaman aşımı, 30 dk oturum TTL, güvenli fallback yanıtı ve `/health` + `/ready` kontrolleri. |

## Sistem Mimarisi

```mermaid
flowchart TD
    subgraph Client ["İstemci Katmanı"]
        UI["React 19 Web Arayüzü (Glassmorphism + STT)"]
        CLI["Terminal CLI (cli.py)"]
    end

    subgraph API ["API ve Güvenlik"]
        AUTH["PyJWT Auth ve slowapi (8 istek/dk)"]
        FAST["FastAPI Backend (Port 8000)"]
    end

    subgraph RAG ["Hibrit RAG Motoru"]
        REWRITE["Akıllı Sorgu Zenginleştirme"]
        RRF["Reciprocal Rank Fusion (k=60, top_k=2)"]
        BM25["BM25 Anahtar Kelime Arama"]
        VEC["PGVector Semantik Arama"]
        LLM["Gemini 3.1 Flash Lite (LCEL)"]
        STT["Gemini 2.5 Flash (STT)"]
    end

    subgraph Data ["Veri ve İzleme"]
        PG["PostgreSQL 16 + pgvector"]
        TEL["Lokal Telemetri ve Opsiyonel LangSmith"]
    end

    UI --> AUTH
    CLI --> REWRITE
    AUTH --> FAST
    FAST --> STT
    FAST --> REWRITE
    REWRITE --> RRF
    RRF --> BM25
    RRF --> VEC
    VEC --> PG
    BM25 --> LLM
    VEC --> LLM
    LLM --> UI
    FAST --> PG
    FAST --> TEL
```

## Teknoloji Yığını

| Katman | Teknoloji |
| :--- | :--- |
| **LLM** | Gemini 3.1 Flash Lite (`gemini-3.1-flash-lite`) |
| **Embedding** | Google Generative AI Embeddings (`models/gemini-embedding-001`) |
| **Ses Çözümleme (STT)** | Gemini 2.5 Flash (`google-genai`) + tarayıcı `MediaRecorder` |
| **Backend** | FastAPI `0.139` · LangChain LCEL · SQLAlchemy Async · Alembic |
| **Veritabanı** | PostgreSQL 16 · `pgvector` (`ankane/pgvector:v0.5.1`) |
| **Hibrit Arama** | `rank-bm25` + `langchain-postgres` + Reciprocal Rank Fusion (`k=60`) |
| **Frontend** | React `19` · Vite `8` · TypeScript `6` · `react-markdown` · Vanilla CSS |
| **Güvenlik** | PyJWT (`HS256`, 24 saat) · Bcrypt · `slowapi` (`8/minute`) · CORS |
| **DevOps** | Docker (Multi-Stage Build) · Docker Compose · Tek port (`8000`) |
| **İzleme** | Lokal AI Telemetri Dashboard · Opsiyonel LangSmith |

## Kurulum ve Çalıştırma

### Ön Koşullar

- **Docker ve Docker Compose** *(önerilen)* veya **Python 3.11+**, **Node.js 20+** ve `pgvector` eklentili **PostgreSQL**
- Bir Google Gemini API anahtarı (`GOOGLE_API_KEY`)

### Seçenek 1 — Docker Compose (Önerilen)

```bash
git clone https://github.com/faydinrepo/brewbuddy_-ablon.git
cd brewbuddy_-ablon/brewbuddy_şablon
cp .env.example .env   # .env içindeki GOOGLE_API_KEY değerini doldurun
docker compose up -d --build
```

- Konteyner açılışında `alembic upgrade head` otomatik çalışır.
- Bilgi tabanı belgelerini (`data/*.md`) vektör veritabanına yüklemek için yerel ortamda `DATABASE_URL` adresini `localhost:5432` olarak ayarlayıp `python ingest.py` çalıştırabilir veya arayüzdeki **Admin Paneli → Belgeler** sekmesinden `PDF`, `MD`, `TXT` yükleyebilirsiniz.
- Uygulama adresi: **`http://localhost:8000`**
- Etkileşimli API dokümantasyonu (Swagger UI): **`http://localhost:8000/docs`**

### Seçenek 2 — Yerel Geliştirme Ortamı

```powershell
cd brewbuddy_şablon

# 1. Python bağımlılıkları (sanal ortam aktifken)
pip install -r requirements.txt

# 2. Ortam değişkenleri (.env oluşturup GOOGLE_API_KEY ve DATABASE_URL girin)
Copy-Item .env.example .env

# 3. Veritabanı şeması ve ilk belge indekslemesi
alembic upgrade head
python ingest.py

# 4. React ön yüz derlemesi (geliştirme için: npm run dev)
cd web
npm ci
npm run build
cd ..

# 5. FastAPI sunucusunu başlat (tek port: 8000)
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Seçenek 3 — Terminal (CLI) Modu

```bash
cd brewbuddy_şablon
python cli.py
```

Çıkmak için `çık` yazmanız yeterlidir.

## Ortam Değişkenleri

Uygulama ayarları `brewbuddy_şablon/.env` dosyasından okunur (şablon: `.env.example`):

| Değişken | Zorunlu | Varsayılan | Açıklama |
| :--- | :---: | :--- | :--- |
| `GOOGLE_API_KEY` | Evet | — | Gemini LLM, Embedding ve STT için API anahtarı. |
| `DATABASE_URL` | Hayır | `postgresql+asyncpg://postgres:postgres@localhost:5432/brewbuddy` | PostgreSQL + `pgvector` bağlantı adresi. |
| `JWT_SECRET_KEY` | Önerilen | *(dev varsayılanı)* | JWT imzalama anahtarı (üretimde mutlaka değiştirin). |
| `CORS_ORIGINS` | Hayır | `localhost:5173, localhost:8000, ...` | Virgülle ayrılmış izin verilen origin listesi. |
| `LANGCHAIN_TRACING_V2` | Hayır | `false` | LangSmith izlemeyi açmak için `true` yapın. |
| `LANGCHAIN_API_KEY` | Hayır | `""` | LangSmith API anahtarı (opsiyonel). |
| `LANGCHAIN_PROJECT` | Hayır | `brewbuddy-ai` | LangSmith proje adı. |

## API Uç Noktaları

<details>
<summary><b>Tüm REST ve SSE uç noktalarını görüntüle (13 endpoint)</b></summary>

<br />

#### Sağlık Kontrolleri
| Metot | Yol | Yetki | Açıklama |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | Açık | Servisin ayakta olduğunu doğrular. |
| `GET` | `/ready` | Açık | PostgreSQL bağlantısı ve vektör deposu hazır durumunu kontrol eder. |

#### Kimlik Doğrulama (`/v1/auth`)
| Metot | Yol | Yetki | Açıklama |
| :--- | :--- | :---: | :--- |
| `POST` | `/v1/auth/register` | Açık | Yeni kullanıcı kaydı oluşturur ve JWT token döner. |
| `POST` | `/v1/auth/login` | Açık | Giriş yapar ve 24 saatlik Bearer JWT token döner. |
| `GET` | `/v1/auth/me` | JWT | Aktif kullanıcının profil bilgilerini döner. |
| `GET` | `/v1/auth/users` | JWT | Kayıtlı kullanıcı listesini döner (Admin Paneli). |

#### Sohbet, Oturum ve Ses (`/v1`)
| Metot | Yol | Yetki | Açıklama |
| :--- | :--- | :---: | :--- |
| `POST` | `/v1/chat` | Opsiyonel JWT | Hibrit RAG ile tek seferlik JSON yanıt üretir (`8/dk` limit). |
| `POST` | `/v1/chat/stream` | Opsiyonel JWT | SSE üzerinden gerçek zamanlı akış yanıtı üretir (`8/dk` limit). |
| `GET` | `/v1/sessions` | JWT | Kullanıcının sohbet oturumlarını listeler. |
| `GET` | `/v1/history/{session_id}` | JWT | Belirtilen oturumun mesaj geçmişini getirir. |
| `POST` | `/v1/reset` | Opsiyonel JWT | Oturum geçmişini temizler. |
| `DELETE` | `/v1/sessions/{session_id}` | JWT | Sohbet oturumunu kalıcı olarak siler. |
| `POST` | `/v1/transcribe` | JWT | Ses dosyasını Gemini 2.5 Flash ile Türkçe metne çevirir. |

#### Yönetim ve Telemetri (`/v1/admin`)
| Metot | Yol | Yetki | Açıklama |
| :--- | :--- | :---: | :--- |
| `POST` | `/v1/admin/ingest` | JWT | `PDF`, `MD`, `TXT` belgesini PGVector'a ekler ve BM25 indeksini yeniler. |
| `GET` | `/v1/admin/telemetry` | JWT | Son 30 sorgunun gecikme ve sorgu zenginleştirme istatistiklerini döner. |

</details>

## Proje Yapısı

```text
brewbuddy_-ablon/
├── README.md                        # Depo ana sayfası dokümantasyonu
├── takip/                           # Proje takip, yol haritası ve eval kayıtları
│   └── eval-sonuclari.md            # Recall@k değerlendirme geçmişi
├── arsiv/                           # Önceki taslak ve kurgu veri dosyaları
└── brewbuddy_şablon/                # Ana uygulama dizini
    ├── README.md                    # Uygulama içi dokümantasyon
    ├── Dockerfile                   # Multi-stage React + FastAPI imajı
    ├── docker-compose.yml           # PostgreSQL (pgvector) + App servisleri
    ├── .env.example                 # Ortam değişkenleri şablonu
    ├── requirements.txt             # Python bağımlılıkları
    ├── alembic.ini                  # Alembic migration yapılandırması
    ├── cli.py                       # Terminal sohbet arayüzü
    ├── ingest.py                    # Markdown belgelerini PGVector'a indeksleme
    ├── eval.py                      # Retrieval kalitesi (Recall@k) değerlendirmesi
    ├── app/
    │   ├── main.py                  # FastAPI giriş noktası, middleware ve static mount
    │   ├── api/v1/                  # auth.py ve chat.py router'ları
    │   ├── core/                    # config.py, auth.py (JWT/Bcrypt), limiter.py
    │   ├── db/                      # models.py, session.py, repository.py
    │   ├── schemas/                 # Pydantic istek/yanıt şemaları
    │   └── services/                # rag.py, hybrid_retriever.py, query_rewriter.py, transcribe.py
    ├── data/                        # Bilgi tabanı (kilavuz.md, sss.md, urun.md, yorumlar.md)
    ├── docs/                        # Demo çıktıları (demo_ciktisi.md)
    ├── migrations/                  # Alembic şema migration dosyaları
    ├── tests/                       # test_auth_and_ratelimit.py, test_chat.py, test_rrf.py
    └── web/                         # React 19 + Vite 8 + TypeScript 6 ön yüz uygulaması
```

## Testler ve Değerlendirme

### Birim ve Entegrasyon Testleri

```bash
cd brewbuddy_şablon
pytest
```

Test kapsamı: kimlik doğrulama ve hız sınırlama (`test_auth_and_ratelimit.py`), sohbet uç noktaları (`test_chat.py`) ve Reciprocal Rank Fusion algoritması (`test_rrf.py`).

### Retrieval Kalitesi (`Recall@k`)

```bash
cd brewbuddy_şablon
python eval.py
```

`eval.py` üzerinde `hybrid`, `mmr` ve `similarity` stratejileri karşılaştırılabilir. Kayıtlı ölçümler [`takip/eval-sonuclari.md`](takip/eval-sonuclari.md) dosyasında tutulmaktadır:

| Tarih | Chunk Size | Overlap | `k` | Strateji | Recall@k | Not |
| :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| 2026-07-17 | 500 | 50 | 4 | `mmr` | **8/8 (%100)** | baseline |
| 2026-07-17 | 500 | 50 | 4 | `similarity` | 7/8 (%88) | baseline |
| 2026-07-23 | 500 | 50 | 4 | `similarity (pgvector)` | 7/8 (%88) | T22 pgvector migration |

Örnek sohbet çıktısı için [`brewbuddy_şablon/docs/demo_ciktisi.md`](brewbuddy_şablon/docs/demo_ciktisi.md) dosyasına göz atabilirsiniz.

---

<div align="center">
  <sub><b>BrewBuddy AI</b> — FastAPI · LangChain LCEL · PostgreSQL (pgvector) · Gemini · React 19 ile geliştirildi.</sub>
</div>

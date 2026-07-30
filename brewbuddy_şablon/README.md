# BrewBuddy AI — Akıllı Kahve Makinesi Destek Asistanı ☕🤖

BrewBuddy AI; kahve makinesi kılavuzları, ürün bilgileri ve sıkça sorulan soruları kapsayan **Hibrit RAG (Vector + BM25)** mimarisiyle çalışan, kullanıcı üyeliği, rate limit koruması, lokal telemetri takibi ve Docker desteğine sahip uçtan uca üretim seviyesinde bir yapay zeka asistanıdır.

---

## 🏗️ Mimari ve Akış Şeması (System Architecture)

```mermaid
graph TD
    A["👤 Kullanıcı Web UI"] --> B["🔑 Auth & Rate Limiter"]
    B --> C["🚀 FastAPI Backend 8000"]
    C --> D["✍️ Akıllı Sorgu Zenginleştirme"]
    D --> E["🔍 Hibrit Retriever RRF"]
    E --> F["📚 BM25 Arama"]
    E --> G["🐘 PGVector Vektör Arama"]
    F --> H["📝 RAG Context top_k=2"]
    G --> H
    H --> I["🤖 Gemini LLM 3.1 Flash"]
    I --> J["⚡ Streaming Yanıt"]
    J --> K["💾 PostgreSQL Veritabanı"]
    J --> L["📊 Lokal Telemetri Dashboard"]
```

---

## 🛠️ Güncel Teknoloji Yığını (Technology Stack)

| Katman | Seçim |
|--------|-------|
| **LLM** | **Gemini 3.1 Flash Lite** (`gemini-3.1-flash-lite`) |
| **Framework** | **FastAPI** + **LangChain LCEL** |
| **Vector DB & SQL** | **PostgreSQL 16** + **PGVector** (`pgvector`) |
| **Hibrit Arama** | **Reciprocal Rank Fusion (RRF)** = BM25 + PGVector |
| **Ön Yüz (Web)** | **React 18** + **Vite** + **TypeScript** + **Vanilla CSS (Glassmorphism)** |
| **Güvenlik** | **PyJWT** (24 saatlik Token) + **Bcrypt** + **slowapi Rate Limiting (8/dk)** |
| **DevOps** | **Docker** + **Docker Compose** (Multi-Stage Build / Single-Port 8000) |
| **İzleme** | **Lokal AI Telemetri Dashboard** + Opsiyonel **LangSmith** |

---

## 🚀 Çalıştırma Komutları

### 1. Yerel Ortamda Çalıştırma (PowerShell):
```powershell
cd brewbuddy_şablon ; cmd /c "set PATH=C:\Program Files\nodejs;%PATH% & cd web & npm run build" ; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Docker ile Tek Komutla Canlıya Alma:
```bash
docker compose up -d
```

Uygulamanıza **`http://localhost:8000`** adresinden erişebilirsiniz.

---

## 📊 Öne Çıkan Özellikler

- **⚡ Hızlı Yanıt (2-3 saniye):** Akıllı sorgu zenginleştirme baypası ve `top_k=2` ile ultra hızlı LLM üretimi.
- **💥 Thanos Sohbet Silme Animasyonu:** Sohbetler silindiğinde toza dönüşerek kaybolma efekti.
- **👥 Admin Paneli:** Belge yükleme (Ingestion), Kayıtlı Üyeler Tablosu ve Canlı AI Telemetri grafikleri.
- **🎙️ Sesli İletişim (STT):** Web Speech API entegrasyonu ile mikrofonla sesli mesaj gönderme.

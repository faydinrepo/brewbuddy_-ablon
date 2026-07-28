# 🏛️ Endüstri Standardı RAG Mimarisi & Gelecek Yol Haritası (Blueprint & Roadmap)

> Bu döküman, sıfırdan inşa ettiğimiz **BrewBuddy AI RAG projesinin mevcut mimarisini** ve gelecekte kurumsal bir SaaS ürününe dönüştürülmek istendiğinde eklenecek **Geliştirme Yol Haritasını (Roadmap)** içerir.

---

## 1. 📐 Mevcut Tamamlanan Mimari (Current RAG Blueprint)

```mermaid
graph LR
    A[1. Doküman & Metadata Ingestion] --> B[2. pgvector Vektör Deposu & MMR]
    B --> C[3. LangChain LCEL RAG Zinciri]
    C --> D[4. PostgreSQL Sohbet Hafızası]
    D --> E[5. FastAPI Async Backend & Health]
    E --> F[6. SSE Canlı Akış / Streaming]
    F --> G[7. React+TS Single-Port UI]
```

### 🔹 Mimarinin 7 Temel Sütunu:
1. **Doküman & Metadata Ingestion:** Markdown belgelerini okuma, metin parçalama (Chunking) ve kaynak etiketleme (`kilavuz`, `sss`, `urun`, `yorumlar`).
2. **Vektör Veritabanı & Arama:** Gemini Embeddings ile **PostgreSQL `pgvector`** deposunda Benzerlik Araması (Cosine Similarity), **MMR (Maximal Marginal Relevance)** ve Metadata Filtreleme.
3. **Yapay Zeka & RAG Zinciri:** LangChain LCEL ile bağlam ve geçmiş yönlendirmesi. Yanıltıcı kaynakları engellemek için *"bu bilgi elimde yok"* guardrail kuralı.
4. **Kalıcılık & Oturum Hafızası:** PostgreSQL `konusmalar` ve `turlar` tabloları ile veritabanı tabanlı sohbet hafızası.
5. **Kurumsal Async Backend:** FastAPI, `async/await`, Pydantic Settings, 30s LLM zaman aşımı, `X-Request-ID` izlenebilirlik middleware'i, `/health` ve `/ready` sağlık kontrolleri.
6. **Gerçek Zamanlı Canlı Akış:** `POST /v1/chat/stream` Server-Sent Events (SSE) ile kelime kelime daktilo yayını (**TTFB < 0.3s**).
7. **Modern Ön Yüz & Dağıtım:** Vite + React + TypeScript + Glassmorphism UI, Gece/Gündüz Tema Desteği, Kaynak Kartları (Citations), Otomatik Odaklanma, Otomatik Kaydırma ve Tek Port (`:8000`) canlıya alma.

---

## 2. 🚀 Gelecek İlerletme Yol Haritası (Future Expansion Roadmap)

### 🖥️ A. Ön Yüz & Kullanıcı Deneyimi (Frontend & UX) [TAMAMLANTI ✅]
* **📜 Geçmiş Sohbetler Sol Menüsü (Sidebar):** `GET /v1/history/{session_id}` endpoint'i ile ChatGPT tarzı sohbet geçmişi listesi ve eski mesajları ekrana yükleme.
* **🎨 Markdown Render:** Yapay zeka yanıtlarındaki kod blokları, kalın yazılar ve tablolar için `react-markdown` entegrasyonu.
* **🎙️ Sesli Sohbet:** MediaRecorder + Opus 32kbps + Gemini 2.5 Flash STT ile sesli soru sorma ve otomatik sessizlik algılama (VAD).

### 🧠 B. Yapay Zeka & Gelişmiş RAG (Advanced RAG & AI) [TAMAMLANTI ✅]
* **🔍 BM25 + Vector Hibrit Arama (Hybrid Search & RRF):** BM25 anahtar kelime araması ile pgvector semantik aramasını birleştirerek Reciprocal Rank Fusion (RRF) ile %100 kesin eşleşme kalitesi.
* **🎯 Re-ranking (Sıralama İyileştirme):** **FlashRank / Cross-Encoder** ile getirilen belgeleri en alakalıdan en alakasızına yeniden sıralayarak arama kalitesini artırma.
* **✍️ Query Rewriting & HyDE (Sorgu Yeniden Yazımı):** Kısa/muğlak soruları LLM ile zenginleştirip vektör araması için ideal forma sokma.
* **📁 Dinamik Doküman Yükleme (Admin Ingestion Endpoint & UI):** Admin arayüzü ve API üzerinden yeni PDF/TXT dokümanı yükleyip anında pgvector'e indeksleme (Re-indexing).

### 🛡️ C. Güvenlik & Performans (Security & Auth) [TAMAMLANTI ✅]
* **🔑 Kullanıcı Girişi & Yetkilendirme (JWT Auth):** Üyelik sistemi ve kullanıcı bazlı oturum/yetki izolasyonu.
* **🚦 İstek Sınırlama (Rate Limiting):** Kötüye kullanımı engellemek ve API kotasını korumak için kullanıcı başı istek sınırlama (`slowapi`).

### 🐳 D. Dağıtım & İzleme (DevOps & Telemetry) [TAMAMLANTI ✅]
* **📦 Docker & Docker Compose:** PostgreSQL, FastAPI ve Frontend projesini tek bir `docker-compose up` komutuyla her ortamda anında ayağa kaldırma.
* **📊 Yapay Zeka Analitiği (LangSmith / Tracing):** Token kullanımı, yanıt süreleri ve kullanıcı sorularını canlı izleme panelleri.

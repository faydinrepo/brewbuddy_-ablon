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

### 🖥️ A. Ön Yüz & Kullanıcı Deneyimi (Frontend & UX)
* **📜 Geçmiş Sohbetler Sol Menüsü (Sidebar):** `GET /v1/history/{session_id}` endpoint'i ile ChatGPT tarzı sohbet geçmişi listesi ve eski mesajları ekrana yükleme.
* **🎨 Markdown Render:** Yapay zeka yanıtlarındaki kod blokları, kalın yazılar ve tablolar için `react-markdown` entegrasyonu.
* **🎙️ Sesli Sohbet:** Sesle soru sorma (Speech-to-Text) ve yanıtları sesli dinleme (Text-to-Speech).

### 🧠 B. Yapay Zeka & Gelişmiş RAG (Advanced RAG & AI)
* **📁 Dinamik Doküman Yükleme Paneli (Admin Ingestion):** Admin paneli üzerinden sürükle-bırak yöntemiyle yeni PDF/Word yükleme ve otomatik yeniden indeksleme (Re-indexing).
* **🎯 Re-ranking (Sıralama İyileştirme):** **Cohere Rerank** veya **Cross-Encoder** ile getirilen belgeleri en alakalıdan en alakasızına yeniden sıralayarak arama kalitesini %30 artırma.
* **🔍 HyDE (Hypothetical Document Embeddings):** Sorudan sanal bir yanıt üretip vektör aramasını o yanıt üzerinden yapma.

### 🛡️ C. Güvenlik & Performans (Security & Auth)
* **🔑 Kullanıcı Girişi & Yetkilendirme (JWT Auth):** Üyelik sistemi ve kullanıcı bazlı oturum/yetki izolasyonu.
* **🚦 İstek Sınırlama (Rate Limiting):** Kötüye kullanımı engellemek ve API kotasını korumak için kullanıcı başı istek sınırlama (`slowapi`).

### 🐳 D. Dağıtım & İzleme (DevOps & Telemetry)
* **📦 Docker & Docker Compose:** PostgreSQL, FastAPI ve Frontend projesini tek bir `docker-compose up` komutuyla her ortamda anında ayağa kaldırma.
* **📊 Yapay Zeka Analitiği (LangSmith / Tracing):** Token kullanımı, yanıt süreleri ve kullanıcı sorularını canlı izleme panelleri.

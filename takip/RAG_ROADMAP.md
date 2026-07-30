# 🏛️ Endüstri Standardı RAG Mimarisi & Gelecek Yol Haritası (Blueprint & Roadmap)

> Bu döküman, sıfırdan inşa ettiğimiz **BrewBuddy AI RAG projesinin mevcut mimarisini**, tamamlanan geliştirme adımlarını ve `EKSIKLER.md` içindeki tüm açık/tamamlanmış işlerin ilgili görev bölümlerine işlenmiş halini içerir.
> 
> 📄 **Konsolide Master Proje Raporu:** [PROJE_RAPORU.md](file:///c:/Users/Furkan/Desktop/Python/brewbuddy_şablon/takip/PROJE_RAPORU.md) *(T0 - T28 Tüm Görevlerin Detaylı Analizi)*

---

## 1. 📐 Mevcut Tamamlanan Mimari (Current RAG Blueprint)

```mermaid
graph TD
    A["1. Doküman & Metadata Ingestion"] --> B["2. pgvector Vektör Deposu & RRF"]
    B --> C["3. LangChain LCEL RAG Zinciri"]
    C --> D["4. PostgreSQL Sohbet Hafızası"]
    D --> E["5. FastAPI Async Backend & Health"]
    E --> F["6. SSE Canlı Akış / Streaming"]
    F --> G["7. React+TS Single-Port UI"]
```

---

## 2. 🚀 Gelecek İlerletme Yol Haritası (Future Expansion Roadmap)

### 🖥️ A. Ön Yüz & Kullanıcı Deneyimi (Frontend & UX) [TAMAMLANTI ✅]
* **📜 Geçmiş Sohbetler Sol Menüsü (Sidebar):** `GET /v1/history/{session_id}` endpoint'i ile ChatGPT tarzı sohbet geçmişi listesi *(İlgili Eksikler: R5 - localStorage temiz sohbet sıfırlaması ve sidebar entegrasyonu)*.
* **🎨 Markdown Render:** Yapay zeka yanıtlarındaki kod blokları, kalın yazılar ve tablolar için `react-markdown` entegrasyonu *(İlgili Eksikler: Y1 - react-markdown ile tam zengin metin renderı [TAMAMLANTI ✅])*.
* **🎙️ Sesli Sohbet:** MediaRecorder STT ile sesli soru sorma *(İlgili Eksikler: K5 - asyncio.to_thread ile senkron ses çözümleme event-loop iyileştirmesi)*.
* **♿ Arayüz Erişilebilirliği & Mimari Temizlik:** Ön yüz bileşenlerinin düzenlenmesi *(İlgili Eksikler: K19 - aria-label/role ekran okuyucu desteği, K21 - App.tsx dosyasının alt bileşenlere ayrılması)*.

### 🧠 B. Yapay Zeka & Gelişmiş RAG (Advanced RAG & AI) [TAMAMLANTI ✅]
* **🔍 BM25 + Vector Hibrit Arama (Hybrid Search & RRF):** BM25 anahtar kelime araması ile pgvector semantik aramasını birleştirerek Reciprocal Rank Fusion (RRF) ile %100 kesin eşleşme kalitesi *(İlgili Eksikler: K1 - RRF eval ölçümü, K13 - BM25 ve pgvector chunk boyutu/dosya türü senkronizasyonu, K14 - çoklu uvicorn worker'larında BM25 indeks tazeleme)*.
* **🎯 Re-ranking (Sıralama İyileştirme):** **FlashRank / Cross-Encoder** ile getirilen belgeleri en alakalıdan en alakasızına yeniden sıralayarak arama kalitesini artırma *(İlgili Eksikler: Y2 - FlashRank ikincil re-ranker model entegrasyonu)*.
* **✍️ Query Rewriting & HyDE (Sorgu Yeniden Yazımı):** Kısa/muğlak soruları LLM ile zenginleştirip vektör araması için ideal forma sokma *(İlgili Eksikler: Y3 - akilli_sorgu_hazirla optimizasyonu ve HyDE hipotetik doküman üretimi)*.
* **📁 Dinamik Doküman Yükleme (Admin Ingestion Endpoint & UI):** Admin arayüzü ve API üzerinden yeni PDF/TXT dokümanı yükleyip anında pgvector'e indeksleme *(İlgili Eksikler: K3 - ingest hata yönetimi uyarısı, K9 - çift indeksleme önleme pre_delete_collection)*.

### 🛡️ C. Güvenlik & Performans (Security & Auth) [TAMAMLANTI ✅]
* **🔑 Kullanıcı Girişi & Yetkilendirme (JWT Auth):** Üyelik sistemi ve kullanıcı bazlı oturum/yetki izolasyonu *(İlgili Eksikler: G1 - tüm chat/session endpoint'lerinde token zorunluluğu, G2 - Konusma.kullanici_id ile %100 kullanıcı sohbet izolasyonu, G3 - /v1/auth/users admin listesi yetki kontrolü, G5 - JWT secret'ının .env zorunlu kılınması)*.
* **🚦 İstek Sınırlama (Rate Limiting):** Kötüye kullanımı engellemek için kullanıcı başı istek sınırlama `slowapi` *(İlgili Eksikler: K16 - /health, /ready ve statik varlıkların rate limit dışı bırakılması, proxy IP eşleme)*.
* **🛡️ Admin Kapıları & CORS Güvenliği:** API güvenlik kapılarının sıkılaştırılması *(İlgili Eksikler: G4 - /v1/admin/* kapılarına yetki ve path-traversal filtresi, G6 - CORS_ORIGINS `.env` alan adı sınırlaması)*.

### 🐳 D. Dağıtım & İzleme (DevOps & Telemetry) [TAMAMLANTI ✅]
* **📦 Docker & Docker Compose:** PostgreSQL, FastAPI ve Frontend projesini tek bir `docker-compose up` komutuyla her ortamda anında ayağa kaldırma *(İlgili Eksikler: B1-B6 - Dockerfile, requirements.txt, alembic.ini ve migration blokajları [DÜZELTİLDİ ✅], K15 - compose data/ volume ve healthcheck yapılandırması)*.
* **📊 Yapay Zeka Analitiği (Lokal Telemetri & LangSmith):** Token kullanımı, yanıt süreleri ve kullanıcı sorularını canlı izleme panelleri *(İlgili Eksikler: G7 - telemetri ham soru temizleme periyodu, Y4 - LangSmith callback zinciri ve lokal telemetri tablosu, R1 - 504 Timeout Error zaman aşımı fırlatma düzeltmesi)*.

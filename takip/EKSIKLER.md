# BrewBuddy — Açık Eksikler

> **Yöntem:** kod okuması + statik doğrulama (2026-07-29). Her madde `dosya:satır` ile bağlanmıştır; hiçbiri tahmin değildir.
> **Kapsam:** `brewbuddy_şablon/takip/RAG_ROADMAP.md` A/B/C/D bölümleri + bunların dışında kodda bulunan sorunlar.
> **Kaynak denetim:** `takip/ILERLEME.md` → "Roadmap Denetimi" bölümü.

## Durum özeti

| Grup | Adet | Durum |
|---|---|---|
| 🔴 Blokaj (uygulama ayağa kalkmıyor) | 6 | ✅ **Giderildi** — aşağıda "Kapatılanlar" |
| 🟠 Güvenlik | 5 | ⬜ Açık |
| 🟡 Gerileme (önce çalışıyordu) | 5 | ⬜ Açık |
| 🟢 Yapılmamış roadmap maddesi | 4 | ⬜ Açık |
| ⚪ Kalite / kanıt / bakım | 12 | ⬜ Açık |

---

## ✅ Kapatılanlar (blokajlar)

Bu altı madde `docker-compose up`'ın ve taze kurulumun önündeki engellerdi; düzeltildi.

| # | Neydi | Düzeltme |
|---|---|---|
| B1 | `Dockerfile` repoda olmayan `pyproject.toml`'u kopyalıyordu → build patlıyordu | Satır kaldırıldı |
| B2 | `requirements.txt` A/B/C/D commit'lerinde hiç güncellenmemişti; 9 çalışma-zamanı bağımlılığı eksikti (`slowapi`, `PyJWT`, `bcrypt`, `langchain-postgres`, `psycopg`, `rank-bm25`, `google-genai`, `email-validator`, `python-multipart`) | Eklendi; T22'de emekliye ayrılan `faiss-cpu` ve hiç import edilmeyen `scrapling[fetchers]` çıkarıldı; `scrape.py`'nin kullandığı ama bildirilmemiş `requests` eklendi |
| B3 | `docker-compose.yml` `GEMINI_API_KEY` geçiyordu, `Settings.google_api_key` zorunlu → konteyner `ValidationError` ile ölüyordu | `GOOGLE_API_KEY`'e çevrildi; `.env.example` de aynı ada hizalandı |
| B4 | Hiçbir yerde `alembic upgrade head` yoktu; `alembic.ini` ve `migrations/` imaja hiç kopyalanmıyordu → taze DB'de tablo oluşmuyordu | Dosyalar imaja kopyalanıyor, `CMD` migration'ı sunucudan önce çalıştırıyor |
| B5 | `kullanicilar`, `telemetri` tabloları ve `konusmalar.kullanici_id`, `turlar.kaynaklar` kolonları için Alembic revizyonu yoktu (tek revizyon `f71c8d76ba83`); testler `Base.metadata.create_all` kullandığı için gizleniyordu | `a3f2c19d4e77` revizyonu yazıldı |
| B6 | `.dockerignore` `data/`'yı hariç tutuyordu ama `Dockerfile` `COPY data/` yapıyordu → BM25 boş indeksle açılıp sessizce tek dummy dokümana düşecekti (`hybrid_retriever.py:116`) | `.dockerignore`'dan çıkarıldı |

**Doğrulama:** bağımlılık kümesi `pip install --dry-run` ile çakışmasız çözüldü; `langchain-postgres 0.0.17` metadata'sı `langchain-core<2.0` istiyor (1.4.8 uyumlu) ve `PGVector.__init__` imzası `rag.py:42-48`'deki çağrıyla birebir eşleşiyor; `alembic upgrade head --sql` iki revizyonu tek head'de hatasız üretiyor ve çıkan DDL `Base.metadata`'nın ürettiği DDL ile aynı.

---

## 🟠 Güvenlik (5)

### G1 — Hiçbir endpoint korunmuyor
`get_mevcut_kullanici` (`app/api/v1/auth.py:21`) yalnız `/me`'de kullanılıyor ve token yoksa 401 yerine `None` dönüyor. `/v1/chat`, `/v1/chat/stream`, `/v1/sessions`, `/v1/history/{sid}`, `/v1/reset`, `/v1/transcribe`, `/v1/admin/*` — hepsi kimliksiz erişilebilir. Ön yüz her istekte `Authorization` header'ı yolluyor (`web/src/api.ts:36`) ama sunucu bakmıyor; güvenlik tiyatrosu.

**Çözüm:** `Depends(get_mevcut_kullanici)`'yi 401 fırlatan bir varyantla (`get_zorunlu_kullanici`) chat + sessions + history + reset rotalarına bağla.

### G2 — Kullanıcı bazlı izolasyon yok
`Konusma.kullanici_id` kolonu var (`app/db/models.py:22`) ama **hiçbir yerde yazılmıyor** — `repository.tur_ekle:67` `Konusma(id=sid, son_erisim=now)` diyor, `kullanici_id` geçmiyor. Sonuç: `GET /v1/sessions` (`repository.py:21`) **herkesin oturumunu herkese** döndürüyor ve `GET /v1/history/{sid}` ile herhangi birinin sohbeti okunabiliyor. Roadmap C'nin "kullanıcı bazlı oturum/yetki izolasyonu" iddiası karşılanmıyor.

**Çözüm:** `tur_ekle`'ye `kullanici_id` parametresi; `oturumlari_getir`/`oturum_detay_getir`'e `WHERE kullanici_id = :uid` filtresi.

### G3 — `/v1/auth/users` kimliksiz kullanıcı listesi döküyor
`app/api/v1/auth.py:95` tüm kayıtlı e-postaları, adları ve kayıt tarihlerini auth kontrolü olmadan döndürüyor. Doğrudan bilgi sızıntısı.

### G4 — Admin endpoint'leri açık
`POST /v1/admin/ingest` (`app/api/v1/chat.py:39`) kimliksiz; herkes `data/` altına dosya yazabilir (`chat.py:54` `DATA_DIR / filename` — path traversal filtresi de yok, `filename` doğrudan kullanılıyor) ve indeksi zehirleyebilir. `GET /v1/admin/telemetry` (`chat.py:135`) tüm kullanıcı sorularını kimliksiz döküyor.

### G5 — JWT secret'ı kodda gömülü production varsayılanı taşıyor
`app/core/auth.py:7` ve `app/core/config.py:19` `"brewbuddy_super_secret_jwt_key_2026_production"` varsayılanını kullanıyor; `.env` verilmezse sessizce bu değerle imzalanır. `google_api_key` gibi zorunlu (`str`, varsayılansız) olmalı.

---

## 🟡 Gerilemeler (5)

### R1 — 504 zaman aşımı yolu ölü
`app/services/rag.py:142` `except Exception:` `TimeoutError`'ı yutuyor. T19'da bilerek yazılan `except TimeoutError: raise` (commit `30deb0e`) hibrit commit'inde (`6eb2385`) silinmiş. Sonuç: `asyncio.wait_for` 30 sn'de patlasa bile istemci **200 + "Üzgünüm, yanıt üretilirken bir sorun oluştu."** görüyor; `app/main.py:69`'daki 504 handler'a `/v1/chat`'ten asla ulaşılmıyor. Ön yüzdeki 504 dalı (`api.ts:233`) da ölü kod.

**Çözüm:** `except Exception`'dan önce `except TimeoutError: raise` geri konur (tek satır).

### R2 — MMR runtime'dan çıkmış
T13'ün başlık sonucu (Recall@4 %88 → %100) artık çalışmıyor: `rag.py:95` ve `rag.py:165` `search_type="similarity"` sabit. `RAG_ROADMAP.md`'nin 2. mimari sütunu hâlâ MMR diyor, `takip/ILERLEME.md`'nin T13 maddesi de öyle. Yorum aramalarındaki çeşitlilik gerekçesi (yüzlerce benzer yorum) hâlâ geçerli ama karşılığı kodda yok.

### R3 — `top_k` 4 → 2'ye düştü, eval yeniden koşulmadı
`rag.py:101` ve `rag.py:171` `top_k=2` (hız için). `takip/ILERLEME.md`'deki tüm Recall@4 ölçümleri k=4 ile alınmıştı; k=2'de ne olduğu ölçülmedi. Tablodaki %88 artık üretimdeki davranışı temsil etmiyor.

### R4 — `cli.py` T22'den beri kırık
`cli.py:12` `from app.services.rag import answer, safe_load_faiss, INDEX_DIR` — `safe_load_faiss` ve `INDEX_DIR` pgvector migration'ında silindi. `python cli.py` → `ImportError`. Ödev 1'in T2 çıktısı çalışmıyor.

### R5 — `localStorage` oturum kalıcılığı kapatıldı
T24 "localStorage ile oturum kalıcılığı" diyor; `web/src/App.tsx:148-151` sayfa her açılışta `brewbuddy_session`'ı siliyor ("sıfır temiz sohbet ile başla"). Kasıtlı görünüyor — sidebar işlevi devralıyor — ama T24 anlatısı güncellenmemiş.

---

## 🟢 Yapılmamış roadmap maddeleri (4)

### Y1 — A2: Markdown render (`react-markdown`) yok
`web/package.json` bağımlılıklarında `react-markdown` yok. `App.tsx:14` `metniFormatla` markdown'ı **render etmiyor, siliyor**: `**`/`***` kırpılıyor, `#` başlıkları atılıyor, `*` madde imi `•`'ye çevriliyor. Kod bloğu, tablo, link, satır-içi kod desteği yok. Roadmap'in vaadi (kod blokları, kalın yazılar, tablolar) karşılanmamış — tam tersi yapılmış.

### Y2 — B2: Re-ranking (FlashRank / Cross-Encoder) yok
Repoda flashrank/cross-encoder/sentence-transformers izi yok. RRF (`hybrid_retriever.py:90-105`) *rank füzyonu*dur — iki listeyi sıra numarasına göre harmanlar, dokümanları modelle yeniden puanlamaz. Roadmap ✅ işaretli ama madde yapılmamış.

### Y3 — B3: HyDE yok, query rewriting neredeyse hiç tetiklenmiyor
Query expansion var (`app/services/query_rewriter.py`), HyDE (hipotetik doküman üretip onu embed etme) yok. Ayrıca iki kapı birbirini yiyor:
- `rag.py:72` — ≤4 kelime **ve** geçmiş yoksa → atla
- `query_rewriter.py:23` — ≥6 kelime → atla

Kesişim: pratikte yalnız **5 kelimelik** sorular (veya geçmişi olan ≤5 kelimelik sorular) zenginleştiriliyor. Özelliğin çalıştığı bant çok dar.

### Y4 — D2: LangSmith yalnızca kablolandı
`app/core/config.py:29-32` `langchain_tracing_v2=true` ise `LANGCHAIN_*` env'lerini set ediyor; varsayılan `false` ve çalıştırıldığına dair hiçbir kayıt/çıktı yok. Üstelik `rag.py:105,175` retriever'ı `.ainvoke()` yerine **private** `_aget_relevant_documents()` ile çağırdığı için callback/tracing zinciri o adımda kopar — tracing açılsa bile retrieval span'i görünmez.

Yerine kurulan yerel telemetri **çalışıyor** ve hedefi büyük ölçüde karşılıyor: `telemetri` tablosu (`models.py:35`), `GET /v1/admin/telemetry`, admin sekmesi, `rag.py:118` stdout logu.

---

## ⚪ Kalite / kanıt / bakım (12)

### K1 — Hibrit aramanın "%100" iddiası ölçülmemiş
`eval.py:8` hâlâ `RETRIEVER_TYPE = "similarity"` ve `eval.py:42` doğrudan `store.similarity_search` çağırıyor — `ReciprocalRankFusionRetriever` eval hattından **hiç geçmiyor**. `takip/eval-sonuclari.md`'nin son satırı `2026-07-23`, hibrit commit'i (`6eb2385`) ondan sonra. Roadmap B1'deki "%100 kesin eşleşme kalitesi" hiçbir ölçümle desteklenmiyor.

**Çözüm:** `eval.py` hibrit retriever'ı `top_k=2` ile koşsun, satırı `hybrid (RRF)` etiketiyle loglasın.

### K2 — A/B/D için test yok
`tests/` altında yalnız `test_chat.py` (T19–T21 kapsamı) ve `test_auth_and_ratelimit.py` (C) var. Test edilmeyenler: `ReciprocalRankFusionRetriever` (RRF matematiği dahil), `zenginlestirilmis_sorgu_uret`, `POST /v1/transcribe`, `POST /v1/admin/ingest`, `GET /v1/admin/telemetry`, `GET /v1/sessions`, `GET /v1/history/{sid}`, `DELETE /v1/sessions/{sid}`.

RRF skorlaması saf fonksiyon — DB'siz, LLM'siz, tek dosyalık deterministik test yazılabilir; en ucuz kazanç orada.

### K3 — Sessiz hata: ingest başarısız olsa da "basarili" dönüyor
`app/api/v1/chat.py:79-82` — `store.add_documents(split_docs)` hatası `print` ile yutuluyor, fonksiyon yine `{"durum": "basarili", "chunk_sayisi": N}` döndürüyor. Kullanıcı belgenin indekslendiğini sanıyor, vektör deposunda hiçbir şey yok.

### K4 — Sessiz hata: ön yüz veri çekme hataları boş sonuca düşüyor
`api.ts` içinde `fetchUsers:83`, `fetchTelemetry:101`, `getMe:118`, `fetchSessions:186`, `fetchSessionHistory:201` — hepsi `catch` edip boş dizi/null dönüyor. Sunucu 500 verse bile arayüz "hiç kayıt yok" gösteriyor, hata barı çıkmıyor.

### K5 — Senkron Gemini çağrısı event loop'u blokluyor
`app/services/transcribe.py:6` `ses_metne_cevir` senkron (`client.models.generate_content`), `chat.py:33`'te `async def` endpoint'ten doğrudan çağrılıyor. Ses çözümlemesi süresince tüm worker bloke. `asyncio.to_thread(...)` ile sarılmalı.

### K6 — `/v1/sessions` sınırsız ve N+1
`repository.oturumlari_getir:21` tüm `Konusma` satırlarını çekiyor (LIMIT yok), sonra **her biri için ayrı bir SELECT** atıyor (`repository.py:31`) — klasik N+1. 500 oturumda 501 sorgu. Tek `JOIN` + `LIMIT`/`OFFSET` ile çözülür.

### K7 — Kaynak filtresi iki kez uygulanıyor
`rag.py:93` PGVector'a `filter={"kaynak": ...}` veriyor, `hybrid_retriever.py:85-88` aynı filtreyi sonuç üstünde tekrar uyguluyor. Vektör tarafı için gereksiz; BM25 tarafı için gerekli. Niyet yorumla belirtilmeli yoksa biri "gereksiz" diye silinip BM25 sızdırmaya başlar.

### K8 — `_aget_relevant_documents` private API olarak çağrılıyor
`rag.py:105,175` LangChain'in public `.ainvoke()`'u yerine private metodu çağırıyor. Callback/tracing zinciri kopuyor (bkz. Y4) ve LangChain sürüm yükseltmesinde sessizce kırılabilir.

### K9 — `ingest.py` tekrar çalıştırılınca chunk'ları çiftliyor
`ingest.py:63` `PGVector.from_documents(...)` koleksiyonu temizlemeden ekliyor. İkinci `python ingest.py` → her chunk iki kez. `pre_delete_collection=True` ya da açık bir temizleme adımı gerekiyor.

### K10 — Akış `onDone` gelmeden biterse arayüz kalıcı kilitleniyor
`App.tsx:423` daktilo `setInterval`'ı yalnız `akisBittiMi === true` olunca temizleniyor. Bağlantı akış ortasında koparsa `chatStream` `onError` çağırmadan normal dönebilir (`api.ts:325-363` döngüsü `done` ile çıkar) → interval 10 ms'de sonsuz döner, `bekliyor` `true` kalır, girdi kutusu kalıcı kapanır. Sayfa yenilemekten başka çıkış yok.

### K11 — Ölü/eskimiş kod
- `api.ts:207` `chat()` (non-streaming) export ediliyor, `App.tsx` hiç import etmiyor.
- `hybrid_retriever.py:67-68` senkron `_get_relevant_documents` `asyncio.run()` çağırıyor — çalışan bir loop içinden çağrılırsa `RuntimeError`. Şu an kullanılmıyor.
- `rag.py:4` `from operator import itemgetter` ve `rag.py:18` `DATA_DIR` kullanılmıyor.
- `main.py:14-15` `Limiter` ve `get_remote_address` import ediliyor ama `app/core/limiter.py`'deki örnek kullanılıyor.
- `Dockerfile:23` `rm -rf /var/lib/apt-get/lists/*` — doğru yol `/var/lib/apt/lists/*`; temizlik hiç çalışmıyor, imaj gereksiz büyük. `build-essential` + `libpq-dev` de `psycopg[binary]` kullanıldığı için gereksiz.

### K12 — `README.md` T14'ten beri gerçeği anlatmıyor
- "Vector DB: **FAISS**" → T22'de pgvector'e geçildi.
- "LLM: `gemini-2.5-flash`" → `config.py:10` `gemini-3.1-flash-lite`.
- Veri dosyaları `brewbuddy_manual.md`, `siparisler.md`, `garanti.md` olarak listeleniyor → bunlar `arsiv/kurgu-veri/`'ye taşındı; gerçek veri `kilavuz/sss/urun/yorumlar.md`.
- `config.py` kökte gösteriliyor → `app/core/config.py`.
- "tamamen lokalde, dış servis yok" → artık PostgreSQL + pgvector gerekiyor.
- Kurulumda PostgreSQL, `alembic upgrade head`, `web/` derlemesi ve Docker adımlarının hiçbiri yok.

---

## Önerilen sıra

| Sıra | Madde | Gerekçe |
|---|---|---|
| 1 | **R1** (`except TimeoutError: raise`) | Tek satır; 504 sözleşmesini ve ön yüzdeki ölü dalı geri getirir |
| 2 | **G1 + G2 + G3 + G4** | Roadmap C'nin ana iddiası; auth bağlanmadan diğer güvenlik maddeleri anlamsız |
| 3 | **K1** (eval'i hibrit + k=2 ile koş) | B1'in "%100" iddiası ancak böyle kanıtlanır; **R2/R3** kararı da bu ölçüme bağlı |
| 4 | **K2** (RRF birim testi) | DB/LLM gerektirmez; en ucuz regresyon ağı |
| 5 | **K3 + K5 + K10** | Kullanıcıya yalan söyleyen üç sessiz hata |
| 6 | **Y1 / Y2 / Y3 / Y4** | Ya yapılır ya `RAG_ROADMAP.md`'den ✅ kaldırılır — ikisinden biri şart |
| 7 | **K12 + R4** | Dokümantasyon ve `cli.py` gerçeğe hizalanır |

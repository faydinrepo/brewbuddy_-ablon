# BrewBuddy Ödev 2: İlerleme Raporu

Bu dosya Ödev 2 (Konuşma Hafızası + Session) kapsamında tamamlanan adımların ilerlemesini ve çıktılarını içerir.

## Tamamlanan Görevler

*   [x] **T4: Session store (bellek içi hafıza)** (`e9cc515`) - FastAPI `api.py` dosyasında `SESSIONS` sözlüğü oluşturularak session takibi yapıldı.
*   [x] **T5: History-aware chat (takip soruları çalışsın)** (`5d86b45`) - `rag.py` dosyasındaki LCEL zinciri `gecmis` kabul edecek şekilde güncellendi ve takip sorularına doğru cevap verilmesi sağlandı. CLI (`cli.py`) ve API (`api.py`) bu hafızayı kullanacak şekilde entegre edildi.
*   [x] **T6: Session hijyeni (TTL + max history + /reset)** (`dbc8cb9`) - Son erişim damgası ile 30 dk hareketsizlik durumunda geçmiş temizleme (TTL), son 5 turun hafızada tutulması ve `/reset` endpoint'i eklendi.

---

## Mentor Kontrolü (kod okuması, 2026-07-13)

Sıra doğru (T4 → T5 → T6), kilitli stack korunmuş, vector DB'ye dokunulmamış, yeni kütüphane yok (`uuid` + `time` stdlib). Kod kabul kriterlerini karşılıyor:

| Kriter | Durum | Nerede |
|---|---|---|
| İlk istek `session_id`'siz → yeni id dönüyor | ✔ | `api.py:24` |
| Aynı id ile geçmiş birikiyor, farklı id karışmıyor | ✔ | `api.py:28-31` |
| Takip sorusu geçmişe bağlanıyor | ✔ | `rag.py` `{gecmis}` alanı + `format_gecmis` |
| TTL 30 dk → geçmiş sıfırlanıyor | ✔ | `api.py:34` (son-erişim her turda güncelleniyor) |
| Max history = son 5 tur | ✔ | `api.py:47` |
| `/reset` → hatırlamıyor, olmayan id'de 500 yok | ✔ | `api.py:56` (`pop(sid, None)`) |

**Açık kalanlar:**
1. T6'nın üç kabul kriterinden yalnızca `/reset` için doğrulama çıktısı var — max history ve TTL için çıktı yok. (TTL'i elle test etmek için 1800'ü geçici olarak küçültmek yeterli.)
2. `cli.py`'de `gecmis` sınırsız büyüyor; API'deki 5 tur sınırı CLI'ye uygulanmamış. Uzun CLI oturumunda prompt şişer.

---

## Doğrulama Çıktıları

### 1. RAG Konuşma Geçmişi (T5) Test Çıktısı

İlk sorudan sonra dönen `session_id` (`c92a5d25-95f7-41da-aa87-c48032a4c5b9`) ile takip sorusu sorulmuş ve model önceki turda listelenen A123 ile A127 siparişlerini hatırlayarak cevap vermiştir:

```json
{
  "cevap": "Teslimat süresi siparişin durumuna göre değişiklik göstermektedir:\n\n* **Kargoya verilen siparişler:** 2-3 iş günü içinde teslim edilir.\n* **A127 ve A123 numaralı siparişleriniz:** Kargoda oldukları için 2-3 iş günü içerisinde teslim edilmeleri beklenmektedir.\n\nDiğer siparişleriniz (hazırlanıyor, teslim edildi veya iptal edildi durumunda olanlar) için teslimat bilgisi güncel değildir.",
  "session_id": "c92a5d25-95f7-41da-aa87-c48032a4c5b9"
}
```

### 2. `/reset` (Hafıza Sıfırlama) Test Çıktısı

`/reset` isteğinin ardından aynı ID ile aynı takip sorusu sorulduğunda geçmiş silindiği için modelin siparişleri unuttuğu doğrulanmıştır:

```json
{
  "cevap": "Hangi siparişinizden bahsettiğinizi belirtmemişsiniz. Bağlamdaki kargoda olan siparişleriniz için teslimat bilgileri şöyledir:\n\n*   **Sipariş A123:** 2026-06-25 tarihinde kargoya verilmiştir, 2-3 iş günü içinde teslim edilmesi beklenmektedir.\n*   **Sipariş A127:** 2026-06-29 tarihinde kargoya verilmiştir, 2-3 iş günü içinde teslim edilmesi beklenmektedir.\n\nEğer başka bir sipariş hakkında bilgi almak istiyorsanız lütfen sipariş numaranızı belirtin.",
  "session_id": "c92a5d25-95f7-41da-aa87-c48032a4c5b9"
}
```

---

# Ödev 3: Gerçek Veri + Retrieval Kalitesi (T7–T13)

Ödev 1'in 3 kurgu `.md`'sinden gerçek veriye (Philips EP5547) geçilip retrieval hattı ölçülebilir hale getirildi.

## Tamamlanan Görevler

*   [x] **T7: Gerçek veri scrape (Philips EP5547)** (`b49d90c`) - `scrape.py` ile kılavuz, ürün, SSS ve Trendyol yorumları YAML frontmatter ile çekilip `data/*.md`'ye yazıldı.
*   [x] **T8: Kalıcı FAISS indeksi** (`466273d`) - İndeks diske kaydedildi; Windows'ta Türkçe karakterli yol (`ş`) FAISS'i çökertince `tempfile` ile ASCII geçici yolda okuma/yazma yapılıp dosyalar taşındı.
*   [x] **T9: Ingest / serve ayrımı** (`25a2e1a`) - Vektör hazırlığı `ingest.py`'ye taşındı; `rag.py` hafifledi, sunucu açılışı ~20 sn'den ~1 sn'ye indi.
*   [x] **T10: Metadata + kaynak filtresi** (`bf8cf9f`) - Chunk'lara kaynak metadata'sı eklendi; `/chat`'e opsiyonel `kaynak` parametresiyle tek kaynakta (örn. `yorumlar`) arama desteği geldi.
*   [x] **T11: Citations (kaynak gösterme)** (`44c7073`) - Yanıtın altına kullanılan döküman kaynakları (`— kaynak: kilavuz`) yazdırıldı; "bilgi elimde yok" durumunda liste boş döndürülüyor.
*   [x] **T12: Retrieval eval + sonuç logu** (`93d53fa`) - `eval.py` ile 8 dengeli soruluk set; 500/1000/200 chunk boyutlarında Recall@k ölçülüp `eval-sonuclari.md`'ye loglandı.
*   [x] **T13: MMR (yorumlarda çeşitlilik)** (`7f46397`) - Yorum aramalarında MMR retriever aktif; Recall@4 %88 → **%100**.

---

## Değerlendirme Sonuçları (Recall@4)

`eval.py`'nin otomatik doldurduğu tablo:

| Chunk Size | Overlap | k | Retriever | Recall@k | Not |
|---|---|---|---|---|---|
| 500 | 50 | 4 | similarity | 7/8 (%88) | baseline |
| 1000 | 100 | 4 | similarity | 7/8 (%88) | baseline |
| 200 | 20 | 4 | similarity | 7/8 (%88) | baseline |
| 500 | 50 | 1 | similarity | 7/8 (%88) | k=1 |
| 500 | 50 | 4 | similarity | 4/8 (%50) | bozuk sorgu (regression testi) |
| 500 | 50 | 4 | mmr | 8/8 (%100) | seçilen |

**Kararlar:**
1.  **Chunk 500:** 1000/500/200 aynı %88'i verdi; 200 → 837 parça (yüksek maliyet), 1000 → çok geniş bağlam (API sınırı). Denge 500'de.
2.  **MMR sadece yorumlarda:** Kılavuz/ürün/SSS tekrarsız; MMR orada alakasız sonuç getirir. Yüzlerce benzer yorumda çeşitlilik şart → `kaynak="yorumlar"` olunca aktif.
3.  **Regression testi:** Sorgu bilerek bozulunca skor %88 → %50 düştü, log'a yazıldı — test seti gerilemeyi yakalıyor.

---

# Ödev 4–5 (T14–T28)

Bu dosya T13'te duruyor. T14–T28 (prod-grade backend, pgvector migration, React ön yüz, tek-port dağıtım) anlatısı ayrı dosyada: `brewbuddy_şablon/takip/ILERLEME.md`. Commit'ler: `3c3e681` (T22) … `305a982` (T28).

---

# Roadmap Denetimi (kod okuması, 2026-07-29)

`brewbuddy_şablon/takip/RAG_ROADMAP.md` A/B/C/D bölümlerinin dördünü de **TAMAMLANDI ✅** işaretliyor. Kod ile karşılaştırıldığında 11 maddenin **5'i tam, 4'ü kısmi, 2'si yapılmamış**. Aşağısı iddia değil, dosya:satır kanıtı.

| # | Roadmap maddesi | Gerçek | Kanıt |
|---|---|---|---|
| A1 | Geçmiş sohbetler sidebar + `/v1/history/{sid}` | ✅ Tam | `app/api/v1/chat.py:22,27` · `app/db/repository.py:21,45` · `web/src/App.tsx:1036` (+ `DELETE /v1/sessions/{sid}`) |
| A2 | Markdown render (`react-markdown`) | ❌ Yapılmadı | `web/package.json` — bağımlılık yok. `App.tsx:14` `metniFormatla` markdown'ı **render etmiyor, siliyor**: `**`/`***` kırpılıyor, `#` başlık kaldırılıyor, `*` → `•`. Kod bloğu/tablo desteği yok. |
| A3 | Sesli sohbet (MediaRecorder + Opus 32k + STT + VAD) | ✅ Tam | `App.tsx:256-369` (opus 32kbps, AnalyserNode ile 1.3 sn sessizlik) · `chat.py:32` · `app/services/transcribe.py` (gemini-2.5-flash) |
| B1 | BM25 + vektör hibrit (RRF) | ✅ Tam (ölçümsüz) | `app/services/hybrid_retriever.py:54-105` (RRF k=60) · `rag.py:98,168`. **"%100 kesin eşleşme" iddiası doğrulanmadı** — `eval.py:8` hâlâ `RETRIEVER_TYPE="similarity"` ve `store.similarity_search`'ü doğrudan çağırıyor; hibrit hattı eval'den hiç geçmedi. `eval-sonuclari.md` son satırı 2026-07-23, hibrit commit'inden (`6eb2385`) önce. |
| B2 | Re-ranking (FlashRank / Cross-Encoder) | ❌ Yapılmadı | Repoda flashrank/cross-encoder yok. RRF *rank füzyonu*dur, model tabanlı yeniden sıralama değil. |
| B3 | Query Rewriting & HyDE | ⚠ Kısmi | Query expansion var (`app/services/query_rewriter.py`). **HyDE yok.** Ayrıca kapı neredeyse hiç açılmıyor: `rag.py:72` ≤4 kelime + geçmiş yoksa atlıyor, `query_rewriter.py:23` ≥6 kelimede atlıyor → pratikte yalnız 5 kelimelik sorular (veya geçmişli kısa sorular) zenginleşiyor. |
| B4 | Dinamik belge yükleme (admin ingest + UI) | ✅ Tam | `chat.py:39-92` (PDF/TXT/MD → PGVector + BM25 canlı reload) · `App.tsx` ingest modal. |
| C1 | JWT auth + kullanıcı bazlı izolasyon | ⚠ Kısmi | register/login/me + bcrypt + PyJWT + ön yüz modalı çalışıyor (`app/api/v1/auth.py`, `app/core/auth.py`). **Ama hiçbir endpoint korunmuyor.** `get_mevcut_kullanici` yalnız `/me`'de kullanılıyor ve 401 yerine `None` dönüyor. `Konusma.kullanici_id` kolonu var (`models.py:22`) ama hiçbir yerde **yazılmıyor** → `/v1/sessions` herkesin oturumunu herkese döndürüyor; izolasyon yok. |
| C2 | Rate limiting (slowapi) | ✅ Tam | `app/core/limiter.py` (8/dk) · `main.py:44` middleware + 429 handler · `tests/test_auth_and_ratelimit.py:30`. IP bazlı (kullanıcı bazlı değil). |
| D1 | Docker & docker-compose | ⚠ Yazıldı, çalışmaz | 3 somut blokaj — aşağıda "D1 neden ayağa kalkmaz". |
| D2 | LangSmith tracing | ⚠ Sadece kablolandı | `config.py:29-32` env'i set ediyor, varsayılan `false`, çalıştırıldığına dair kayıt yok. Yerine **yerel telemetri** yapılmış ve çalışıyor: `telemetri` tablosu, `GET /v1/admin/telemetry`, admin sekmesi, `rag.py:118` stdout logu. Hedefi fiilen bu karşılıyor. |

### D1 neden ayağa kalkmaz

1.  `Dockerfile:32` → `COPY pyproject.toml ./`; repoda böyle bir dosya **yok** → build burada patlar.
2.  `requirements.txt` A/B/C/D commit'lerinin hiçbirinde güncellenmemiş. Eksikler: `slowapi`, `PyJWT`, `bcrypt`, `langchain-postgres`, `psycopg`, `rank_bm25`, `google-genai`, `email-validator`, `python-multipart`. Build geçse bile açılışta `ImportError`. Buna karşılık T22'de emekliye ayrılan `faiss-cpu` hâlâ listede.
3.  `docker-compose.yml:32` `GEMINI_API_KEY` geçiyor; `Settings.google_api_key` zorunlu (`config.py:8`) → konteyner `ValidationError` ile ölür. `.env.example` de aynı yanlış adı kullanıyor (yerel `.env` doğru: `GOOGLE_API_KEY`).
4.  Hiçbir yerde `alembic upgrade head` adımı yok → taze DB'de tablo oluşmaz.

### Roadmap'te olmayan, kodda bulunan gerilemeler

1.  **504 zaman aşımı yolu ölü.** `rag.py:142` `except Exception` `TimeoutError`'ı yutuyor. T19'daki `except TimeoutError: raise` (`30deb0e`) hibrit commit'inde (`6eb2385`) silinmiş → `main.py:69` handler'ına `/v1/chat`'ten ulaşılamıyor. Şablon ILERLEME'nin T19 maddesi hâlâ tersini yazıyor.
2.  **MMR runtime'dan çıkmış.** T13'ün başlık sonucu (Recall@4 %88 → %100) artık çalışmıyor: `rag.py:95,165` `search_type="similarity"` sabit. Roadmap'in 2. sütunu hâlâ MMR diyor. Ayrıca kaynak filtresi iki kez uygulanıyor (PGVector `filter` + `hybrid_retriever.py:85` post-filtre).
3.  **Migration kayması.** `kullanicilar`, `telemetri` tabloları ve `konusmalar.kullanici_id`, `turlar.kaynaklar` kolonları için Alembic revizyonu yok (tek revizyon: `f71c8d76ba83`). Testler `Base.metadata.create_all` kullandığı için bunu gizliyor.
4.  **`top_k` 4 → 2'ye düştü** (`rag.py:100,171`, hız için). k=2 ile eval hiç koşulmadı; §Değerlendirme tablosundaki %88 artık geçerli değil.
5.  **Kimliksiz veri sızıntısı:** `/v1/auth/users` (`auth.py:95`) tüm kayıtlı e-postaları auth'suz döndürüyor; `/v1/admin/ingest` ve `/v1/admin/telemetry` de açık — ingest endpoint'i `data/`'ya yazıp indeksi zehirlemeye izin veriyor.
6.  **Sessiz hatalar:** `chat.py:81` `store.add_documents` hatası `print` ile yutulup yanıt yine `"durum": "basarili"` dönüyor. `transcribe.py`'daki senkron Gemini çağrısı async endpoint'ten çağrılıyor → event loop bloke.
7.  **A/B/D için test yok.** Yalnız C test getirdi. Hibrit retriever, query rewriter, `/transcribe`, `/admin/ingest`, `/history`, `/sessions` test edilmiyor.

### Kapatma sırası (etki/maliyet)

1.  D1'in 4 blokajı — 20 dk, "docker-compose up" iddiasını gerçek yapar.
2.  Migration kayması — taze kurulumda uygulama açılmıyor.
3.  C1 auth zorunluluğu + `kullanici_id` yazımı — izolasyon iddiasının tamamı buna bağlı.
4.  `except TimeoutError: raise` geri konur — tek satır, 504 sözleşmesini geri getirir.
5.  `eval.py` hibrit retriever'ı k=2 ile ölçsün — B1'in "%100" iddiası ancak böyle kanıtlanır.
6.  A2 (`react-markdown`) ve B2 (re-ranking) — yapılmamış; roadmap'ten ✅ kaldırılmalı ya da yazılmalı.

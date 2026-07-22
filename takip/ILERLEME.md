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

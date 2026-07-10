# BrewBuddy — Demo / Verify Çıktısı

- **Tarih:** 2026-07-09
- **Model:** `gemini-3.1-flash-lite` (kilitli `gemini-2.5-flash` Google tarafında emekli oldu → 404)
- **Embed:** `models/gemini-embedding-001`
- **Ortam:** canlı Google API (global env, `langchain-google-genai==4.2.6`)

## T3 — API demo (`uvicorn api:app` → `POST /chat`)

Hepsi **HTTP 200**.

**S:** `E01 hatası ne demek?`
**C:** E01 hatası, su haznesinin boş olduğu anlamına gelir. Hazneyi MAX çizgisine kadar doldurup yerine oturtmanız gerekmektedir.

**S:** `A123 siparişim nerede?`
**C:** A123 numaralı siparişiniz şu anda kargodadır. 2026-06-25 tarihinde kargoya verilmiştir ve tahmini teslim süresi 2-3 iş günüdür.

**S:** `SN-1002 garantim geçerli mi?`
**C:** SN-1002 seri numaralı ürünün garanti süresi dolmuştur.

**S:** `Bitcoin fiyatı kaç?`  (bağlam dışı — reddetmeli)
**C:** Bu bilgi elimde yok.

## T2 — CLI demo (`python cli.py`, tek oturum)

**S:** `E01 hatası ne demek?`
**C:** E01 hatası, su haznesinin boş olduğu anlamına gelir. Bu durumda hazneyi MAX çizgisine kadar doldurup yerine oturtmanız gerekmektedir.

**S:** `A123 siparişim nerede?`
**C:** A123 numaralı siparişiniz şu anda kargodadır. 25-06-2026 tarihinde kargoya verilmiştir ve tahmini teslim süresi 2-3 iş günüdür.

**S:** `SN-1002 garantim geçerli mi?`
**C:** SN-1002 seri numaralı ürünün garanti süresi dolmuştur.

**S:** `çık`
**C:** Program sonlandırılıyor...

## UYARI-3 düzeltmesi — import-anında build → lazy (2026-07-09)

**Sorun:** `rag.py` vector store'u modül seviyesinde (import anında) kuruyordu → her
`import rag` (CLI açılışı, her uvicorn worker/reload) tüm chunk'ları yeniden embed = paralı
API + yavaş açılış; key/net yoksa import bile patlıyordu.

**Çözüm:** Kurulum `@lru_cache(maxsize=1)`'li `_chain()` fonksiyonuna alındı. `import rag`
artık hiçbir API çağrısı yapmıyor; zincir ilk `answer()` çağrısında bir kez kuruluyor.

**Verify:**
```
# import build yapmıyor:
$ python -c "import rag; print(rag._chain.cache_info())"
CacheInfo(hits=0, misses=0, maxsize=1, currsize=0)      # currsize=0 → import anında kurulmadı

# ilk answer() bir kez kurup cevaplıyor (rag.py):
E01  -> su haznesinin boş olduğu anlamına gelir...        ✅
A123 -> şu anda kargodadır. 2026-06-25...                 ✅
SN-1002 -> garanti süresi dolmuştur.                     ✅
Bitcoin -> Bu bilgi elimde yok.                          ✅
```

## Sonuç
Retrieval + grounding + bağlam-dışı red davranışı doğru çalışıyor. 4/4 kabul sorusu geçti.
UYARI-3 (import-anında build) düzeltildi ve verify edildi → tüm görevler ✅.

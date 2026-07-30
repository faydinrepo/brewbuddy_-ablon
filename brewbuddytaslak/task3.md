# BrewBuddy — Ödev 3: Gerçek Veri + Retrieval Derinleşmesi (intern için)

Bu ödev **task2.md'nin üstüne** biner. T4–T6 bitmiş ve verify geçmiş olmalı.
Görevleri **sırayla** yap: T7 → T8 → T9 → T10 → T11 → T12 (→ T13 opsiyonel).
Bir görevi verify etmeden sonrakine geçme.

Her görevde: **Öğren** · **Adımlar** · **Çalıştır** · **Kabul** · **Takılırsan** · **Commit**.

Kilitli stack: **Gemini (`gemini-3.1-flash-lite`) · LangChain · FAISS · FastAPI**.
Bu ödevde **3 yeni kütüphane** izinli, gerekçeleriyle:

| Kütüphane | Niye | Nerede |
|---|---|---|
| `scrapling` | Trendyol bot koruması var; `requests` boş HTML döner. StealthyFetcher gerçek tarayıcı sürer. | Sadece `scrape.py` (ingest) |
| `pypdf` | Kılavuz PDF; 562 sayfalık dosyadan Türkçe bölümü kesmemiz gerek. | Sadece `scrape.py` (ingest) |
| — | Runtime (`api.py`/`rag.py`) bu ikisini **import etmez**. Scrape bir kereliktir, sunucu ayakta değil. | |

> **Neden bu ödev var:** Ödev 1'de vector DB'yi en basit haliyle kullandık — 3 kurgu `.md`,
> her açılışta baştan embed. O boyutta retrieval **hiç zorlanmaz**, o yüzden hiçbir şey
> öğretmez. Gerçek kılavuz + 4000 gerçek yorumla chunking, metadata ve citation
> **gerçekten** fark yaratır. Session'a (ödev 2) dokunmayacağız.

**Kurgu veri arşivlendi:** eski `data/*.md` → `arsiv/kurgu-veri/`. `data/` şu an **boş** →
T7 bitene kadar `rag.py` çalışmaz. Normal, T7 dolduracak.

---

## Ürün: Philips EP5547/90 (5500 Serisi LatteGo)

Artık kurgu "BrewBuddy X1" yok. Asistan **gerçek** bir makinenin destek asistanı.
Trendyol'da 4.5 puan / **4049 yorum** — yorumlar bizim ikinci korpusumuz.

### Scrape edilecek kaynaklar

| # | Kaynak | URL | Nasıl | → dosya |
|---|---|---|---|---|
| 1 | **Kullanım kılavuzu (PDF)** | `https://dam.versuni.com/m/613d223b9c57025/original/User-Manual-Philips-4400-5500-Series-Fully-Automatic-Espresso-Machines.pdf` | `curl` + `pypdf` | `data/kilavuz.md` |
| 2 | **Trendyol ürün sayfası** | `https://www.trendyol.com/philips/ep5547-90-tam-otomatik-espresso-ve-kahve-makinesi-p-822489334` | Scrapling `StealthyFetcher` | `data/urun.md` |
| 3 | **Trendyol yorumlar** | ürün URL'i + `/yorumlar` | Scrapling `StealthyFetcher` + scroll | `data/yorumlar.md` |
| 4 | **Philips SSS / sorun giderme** | `https://www.philips.com.tr/c-p/EP5547_90/5500-serisi-tam-otomatik-espresso-makinesi/destek` | Scrapling `Fetcher` (bot koruması yok) | `data/sss.md` |

**Doğrulanmış notlar (tahmin değil, denendi):**
- PDF **562 sayfa, 20+ dil**. Türkçe bölüm: **PDF sayfa 442–459** (18 sayfa). Sadece
  onu al — 562 sayfayı embed'lersen hem para yakarsın hem retrieval Almanca chunk döndürür.
- Trendyol'un yorum JSON API'si (`apigw.trendyol.com/.../api/review/822489334`) → **503
  Service Unavailable**. Kapalı. DOM'dan çekeceğiz.
- Philips destek sayfası düz `curl`'e **200** dönüyor → orada stealth gerekmez.

### Hedef veri formatı (`data/*.md`)

Her dosya **YAML frontmatter + markdown gövde**. Frontmatter T10'da metadata filtresine,
T11'de citation'a dönüşecek — o yüzden **şimdiden** doğru yaz:

```markdown
---
kaynak: kilavuz          # kilavuz | urun | yorumlar | sss
baslik: Philips EP5547/90 Kullanım Kılavuzu (Türkçe)
url: https://dam.versuni.com/m/613d223b9c57025/original/...
cekildi: 2026-07-14
---

## Hata kodları
...
```

Gövde kuralları:
- **`## ` başlıkları koru.** Chunking bunlara yaslanacak (T12'de başlık-bazlı bölmeyi denerken lazım).
- **Tablo/liste düzleştir.** PDF'ten gelen kırık satırları (`kah\nve`) birleştir.
- **Yorumlar:** her yorum tek satır: `- **4.5/5** (Ayşe K., 2026-05-02): metin...`
  Puanı ve tarihi at**ma** — "kötü yorumlar ne diyor?" sorusu bunlara dayanacak.
- **Boş/çöp chunk yok.** "Sepete Ekle", "Kargo Bedava" gibi UI metnini temizle.

---

## T7 — Veri toplama (`scrape.py`) (Özet: Philips EP5547/90 kılavuz PDF, ürün sayfası ve 4000+ yorum scraping)
**Öğren:** bot koruması niye var, headless tarayıcı, lazy-load/scroll, PDF text extraction, veri temizliği.
*(Sonradan Eklenen: scrape.py ile Philips EP5547/90 Türkçe kullanım kılavuzu, ürün ve yorum scraping [TAMAMLANDI ✅])*

Amaç: yukarıdaki 4 kaynağı çekip `data/` altına 4 markdown dosyası üret.

**Adımlar:**
1. `pip install scrapling pypdf` → `scrapling install` (tarayıcı indirir). `requirements.txt`'ye ekle.
2. `scrape.py` yaz — 4 fonksiyon, her biri bir dosya üretir:
   ```python
   from scrapling.fetchers import Fetcher, StealthyFetcher

   def cek_kilavuz():   # curl'lenmiş PDF -> pypdf -> sayfa 442-459 -> data/kilavuz.md
   def cek_urun():      # StealthyFetcher.fetch(URUN_URL, network_idle=True) -> baslik/fiyat/ozellikler
   def cek_yorumlar():  # /yorumlar + scroll (lazy-load) -> puan+tarih+metin
   def cek_sss():       # Fetcher.get(DESTEK_URL) -> soru/cevap listesi
   ```
3. Trendyol JS ile render ediyor → `StealthyFetcher.fetch(url, headless=True, network_idle=True)`.
   Yorumlar lazy-load: sayfayı birkaç kez aşağı kaydırman gerek (`page_action` ile).
4. Selector'ları **sen bul**: sayfayı aç, F12 → ilgili elemana sağ tık → Copy selector.
   Sabit kodlama yerine `page.css('...')` sonucu boşsa **hata fırlat** — sessizce boş dosya yazma.
5. Her dosyaya frontmatter'ı yukarıdaki formatta yaz.

**Çalıştır:** `python scrape.py` → `data/` altında 4 dosya.

**Kabul:**
- `data/kilavuz.md` → Türkçe, hata kodları/sorun giderme bölümü **içinde**, başka dil yok.
- `data/yorumlar.md` → **en az 50 yorum**, her birinde puan + metin.
- `data/urun.md` → başlık, fiyat, teknik özellik tablosu.
- 4 dosyanın da frontmatter'ı var ve `kaynak:` alanı doğru.
- `python scrape.py` **ikinci kez** çalıştırılınca patlamıyor (dosyaları üzerine yazıyor).

**Takılırsan:**
- Trendyol boş HTML → `Fetcher` kullanmışsın; `StealthyFetcher` olmalı.
- Yorumlar 20'de kalıyor → scroll etmiyorsun, lazy-load tetiklenmemiş.
- PDF metni bitişik/kırık → `extract_text()` sonrası satır birleştirme yap.
- `UnicodeEncodeError` (Windows) → dosya yazarken `encoding="utf-8"`.

**Commit:** `T7: gercek veri scrape (Philips EP5547)`

---

## T8 — Persistent FAISS (kalıcı index) (Özet: Diske FAISS indeksi kaydetme/yükleme ve non-ASCII path koruması)
**Öğren:** disk I/O, `save_local`/`load_local`, `allow_dangerous_deserialization`, idempotency.
*(Sonradan Eklenen: Diske FAISS indeksi kaydetme/yükleme ve non-ASCII path koruması [TAMAMLANDI ✅])*

**Şu an ne var:** `rag.py:26`'da `@lru_cache(maxsize=1)`. Bu **süreç içi** cache —
`import rag` bir kez kurar, aynı process'te tekrar kurmaz. Ama process kapanınca cache
uçar: `uvicorn --reload` her restart'ta, her CLI açılışında **tüm chunk'lar baştan
embed'lenir** = her seferinde API parası + bekleme. Kılavuz + 4000 yorumla bu artık
"yavaş" değil, "acı verici" olacak.

Amaç: index'i **diske** yaz, varsa oku, yoksa kur.

**Adımlar (`rag.py`):**
1. `INDEX_DIR = Path(__file__).parent / "index"`.
2. `_chain()` içinde:
   ```python
   if INDEX_DIR.exists():
       store = FAISS.load_local(str(INDEX_DIR), embeddings, allow_dangerous_deserialization=True)
   else:
       store = FAISS.from_documents(parcalar, embeddings)
       store.save_local(str(INDEX_DIR))
   ```
3. **⚠ Non-ASCII path tuzağı:** klasör adı `brewbuddy_şablon` — `ş` var. FAISS'in C
   okuyucusu non-ASCII path'i açamaz (`RuntimeError: Error in ... at read_index`).
   Çözüm: `tempfile.mkdtemp()` (ASCII, `C:\Users\...\Temp\...`) içine kaydet/oku, sonra
   `shutil.copytree`/`move` ile `index/`'e taşı. Bunu bir yardımcı fonksiyona sar.
4. `allow_dangerous_deserialization=True` niye gerekli, **oku**: pickle açıyorsun. Kendi
   ürettiğin index'i açmak güvenli; internetten indirdiğin index'i açmak **değil**.
5. `.gitignore`'a `index/` ekle — binary, repo'ya girmez.

**Çalıştır:**
```
rm -rf index/ ; python rag.py      # 1. sefer: kurar, yavaş
python rag.py                       # 2. sefer: yükler, hızlı
```

**Kabul:**
- 1. çalıştırma `index/` klasörünü üretiyor (`index.faiss` + `index.pkl`).
- 2. çalıştırma **gözle görülür hızlı** (embed API çağrısı yok — istersen `print` koy, ölç).
- `index/` silinince yeniden kuruyor (idempotent, elle müdahale gerekmiyor).
- `ş`'li path'te patlamıyor.

**Takılırsan:**
- `RuntimeError ... read_index` → adım 3, ASCII temp path'i atlamışsın.
- `ValueError: allow_dangerous...` → parametreyi geçmemişsin.
- 2. sefer de yavaş → `INDEX_DIR.exists()` false dönüyor; path yanlış (cwd'ye göre mi yazdın?).

**Commit:** `T8: persistent FAISS`

---

## T9 — Ingest / serve ayrımı (`ingest.py`) (Özet: Ingest sürecini ayırarak sadece python ingest.py ile indeksi güncelleme)
**Öğren:** build-time vs serve-time, "index bayatladı" problemi.
*(Sonradan Eklenen: Ingest sürecini ayırarak sadece python ingest.py ile indeksi güncelleme [TAMAMLANDI ✅])*

**Sorun:** T8'den sonra index kalıcı — ama `data/` değişince kimse yeniden indekslemiyor.
Kullanıcı eski cevabı alır ve **bunu fark etmez** (sessiz bug).

Amaç: indeksleme `rag.py`'den çıksın, ayrı bir komut olsun. `rag.py` **sadece okur**.

**Adımlar:**
1. `ingest.py`: `data/*.md` → chunk → embed → `index/`'e yaz. Tek iş bu.
2. `rag.py`: index **yoksa** kurma → net hata ver:
   `raise RuntimeError("index yok — önce: python ingest.py")`.
   > ponytail: "yoksa kendi kursun" cazip ama yanlış — sunucu açılışında sessizce 5 dk
   > embed'lemesi, hatayı gizler. Crash early.
3. `python ingest.py` → `python scrape.py` sonrası çalıştırılacak adım. README'ye yaz:
   `scrape.py` → `ingest.py` → `uvicorn api:app`.

**Kabul:**
- `rm -rf index/ && python rag.py` → **anlaşılır hata** ("önce ingest.py çalıştır"), 5 dakikalık sessiz embed değil.
- `python ingest.py && python rag.py` → çalışıyor.
- `data/` içine yeni dosya at → `ingest.py` → yeni dosyadan cevap geliyor.

**Commit:** `T9: ingest/serve ayrimi`

---

## T10 — Metadata + kaynak filtresi (Özet: Frontmatter kaynak metadata etiketleme ve arama filtresi)
**Öğren:** `Document.metadata`, retriever `search_kwargs={"filter": ...}`, precision.
*(Sonradan Eklenen: metadata kaynak filtresi: kilavuz | urun | yorumlar | sss [TAMAMLANDI ✅])*

**Sorun:** "Kötü yorumlar ne diyor?" sorusuna retriever **kılavuzdan** chunk çekerse cevap çöp olur.

Amaç: her chunk'a kaynağını yaz, gerektiğinde **sadece** o kaynakta ara.

**Adımlar:**
1. `ingest.py`: dosyanın frontmatter'ındaki `kaynak:` alanını oku, her `Document`'in
   `metadata["kaynak"]`'ına koy (`"kilavuz" | "urun" | "yorumlar" | "sss"`).
   Frontmatter'ı gövdeden ayır — embed'lenen metne YAML girmesin.
2. Filtreli retriever:
   ```python
   store.as_retriever(search_kwargs={"filter": {"kaynak": "yorumlar"}})
   ```
3. Soruyu nasıl doğru kaynağa yönlendireceğiz? **En basit yol:** `/chat`'e opsiyonel
   `kaynak` alanı ekle, client söylesin. LLM'e router yazdırma — YAGNI, ödev retrieval.

**Kabul:**
- `kaynak=yorumlar` ile sorulan soruda dönen chunk'ların **hepsi** yorum (yazdır, gör).
- `kaynak` verilmezse eski davranış (hepsinde arar) — kırılmadı.
- "Hata kodu E01 ne demek?" + `kaynak=kilavuz` → kılavuzdan doğru bölüm.

**Commit:** `T10: metadata + kaynak filtresi`

---

## T11 — Citations (kaynak gösterme) (Özet: Yanıtların altına referans metin parçalarını ve kaynak etiketlerini ekleme)
**Öğren:** retriever çıktısını cevaba iliştirme, güven + hata ayıklama.
*(Sonradan Eklenen: Citations / Referans Alınan Kaynak Kartları badge ve metin parçası çıktısı [TAMAMLANDI ✅])*

Amaç: cevapla birlikte "bu nereden geldi" dön. Model uydurduğunda **anında görürsün**.

**Adımlar:**
1. Chain'i, retrieve edilen dokümanları da taşıyacak şekilde kur (`RunnableParallel` ile
   `context` hem prompt'a hem çıkışa gitsin).
2. `answer()` → `{"cevap": ..., "kaynaklar": [{"kaynak": "kilavuz", "parca": "ilk 80 karakter..."}]}`.
3. `api.py` cevabına `kaynaklar` ekle. CLI'de cevabın altına `— kaynak: kilavuz` bas.

**Kabul:**
- Her cevapta en az 1 kaynak dönüyor.
- "Bitcoin fiyatı kaç?" → "bu bilgi elimde yok" **ve** alakasız kaynak listesi göstermiyor.
- Bir cevabın kaynağını elle açıp kontrol ettiğinde **gerçekten** orada yazıyor.

**Commit:** `T11: citations`

---

## T12 — Retrieval eval (`eval.py`) (Özet: Recall@k skoru ölçümü ve eval-sonuclari.md loglama)
**Öğren:** "doğru cevap" değil **"doğru chunk geldi mi"**, regression yakalama.
*(Sonradan Eklenen: Reciprocal Rank Fusion - RRF ile BM25 + PGVector hibrit arama eval.py testi ve top_k=2 hızlandırması [TAMAMLANDI ✅])*

**Neden:** ödev 2'de model 404'ünü **elle** yakaladık. Otomatik olsaydı script yakalardı.
Chunk boyutunu değiştirdiğinde retrieval'ı bozup bozmadığını **ölçemeden** bilemezsin.

**Adımlar:**
1. `eval.py` içine 8–10 soruluk küçük bir set:
   ```python
   SORULAR = [
       ("E01 hatası ne demek?", "kilavuz"),
       ("Makinenin fiyatı ne kadar?", "urun"),
       ("Kullanıcılar süt köpürtücüden şikayetçi mi?", "yorumlar"),
       ...
   ]
   ```
2. Her soru için retriever'ı çalıştır, dönen top-k chunk'ın metadata'sına bak:
   **beklenen kaynak ilk k içinde mi?** → hit/miss.
3. `Recall@k` yazdır: `7/10 (%70)`.
4. **Sonucu logla.** Her `eval.py` çalıştırması `takip/eval-sonuclari.md`'ye **bir satır
   ekler** (üzerine yazmaz — geçmiş kalsın, regression'ı ancak böyle görürsün):
   ```markdown
   | tarih | chunk_size | overlap | k | retriever | Recall@k | not |
   |---|---|---|---|---|---|---|
   | 2026-07-15 | 500 | 50 | 4 | similarity | 7/10 (%70) | baseline |
   | 2026-07-15 | 1000 | 100 | 4 | similarity | 8/10 (%80) | daha iyi |
   ```
   Kod tarafı basit: dosya yoksa başlığı yaz, sonra `open(..., "a", encoding="utf-8")`
   ile satırı append et. Ayar değerlerini elle yazma — `eval.py` bunları koddan/config'ten
   okuyup satıra bassın, yoksa yanlış etiketlenmiş sonuç birikir.
   > ponytail: markdown tablo + append. CSV/SQLite/MLflow yok — 10 satırlık bir log bu.
5. Şimdi asıl ders: `chunk_size`'ı 500 → 1000 → 200 yap, `ingest.py`'yi yeniden çalıştır,
   `eval.py`'yi çalıştır. Hangisi daha iyi? **Rakamla** cevapla, hisle değil.

**Kabul:**
- `python eval.py` → Recall@k skoru basıyor **ve** `takip/eval-sonuclari.md`'ye satır ekliyor.
- İkinci çalıştırma öncekini **silmiyor** — dosyada iki satır var.
- En az 3 farklı `chunk_size` denenmiş, üçü de log dosyasında görünüyor.
- Skoru bozan bir değişiklik yaptığında script **yakalıyor** (log'da düşüş görünüyor).

**Takılırsan:**
- Log her seferinde sıfırlanıyor → `"w"` modunda açmışsın, `"a"` olmalı.
- Tüm satırlar aynı ayarı gösteriyor → ayarları elle yazmışsın, koddan okumuyorsun.

**Commit:** `T12: retrieval eval + sonuc logu`

---

## T13 — MMR (yorumlarda çeşitlilik) — *opsiyonel, T12'siz yapma* (Özet: Soruya benzer ama çeşitli yorum parçaları getiren MMR algoritması)
**Öğren:** relevance vs diversity, `fetch_k`, redundant retrieval.
*(Sonradan Eklenen: RRF rank füzyon araması ve MMR çeşitlilik seçimi entegrasyonu [TAMAMLANDI ✅])*

**Sorun:** 500 yorumun büyük kısmı birbirinin kopyası ("süt köpürtücü harika", "köpürtücü
çok iyi"...). "Kullanıcılar neden şikayetçi?" sorusunda düz similarity, soruya en benzeyen
**4 neredeyse aynı** yorumu döndürür. Model "herkes memnun" der — yanlış cevap, üstelik
kendinden emin. Bu bir **ölçek** sorunu değil (300 chunk hiçbir şey), **çeşitlilik** sorunu.

MMR = "soruya benzer **ama birbirine benzemeyen**" chunk seç.

**Adımlar:**
1. Tek satır:
   ```python
   store.as_retriever(search_type="mmr", search_kwargs={"k": 4, "fetch_k": 20})
   ```
   `fetch_k`: önce 20 aday çek, aralarından çeşitli 4'ünü seç.
2. **Sadece `kaynak=yorumlar`** için aç. Kılavuzda MMR'a gerek yok (92 chunk, tekrar yok) —
   orada çeşitlilik zorlamak alakasız chunk getirir, işi **bozar**.
3. `eval.py`'yi çalıştır, log satırında `retriever` sütunu `mmr` olsun.

**Kabul:**
- `takip/eval-sonuclari.md`'de `similarity` ve `mmr` satırları **yan yana** karşılaştırılabiliyor.
- Yorum sorularında dönen 4 chunk **birbirinden farklı** (yazdır, gözle gör).
- Skor düştüyse **geri al ve öyle yaz** — negatif sonuç da sonuçtur, gizleme.

**Commit:** `T13: MMR (yorumlar)`

---

## Teslim
Her görev için: **çalışan kod** + **verify çıktısı** + **commit**. Commit geçmişi
T7 → T12 (+T13) sırayla görünmeli.

İki ayrı dosya, karıştırma:
- `takip/ILERLEME.md` — **anlatı**: hangi görev bitti, ne öğrendin, hangi karar niye alındı.
- `takip/eval-sonuclari.md` — **ham log**: `eval.py`'nin append ettiği ölçüm satırları. Elle
  düzenleme, script yazar. Sonucu ILERLEME.md'de **yorumla** (hangi ayarı niye seçtin).

## Kurallar
- Kilitli stack dışına çıkma. `scrapling` + `pypdf` **sadece** scrape/ingest'te, runtime'a sızmaz.
- **Session'a (ödev 2) dokunma** — bu ödev sadece retrieval.
- Scrape **tek ürün, tek sefer**. Döngüye alıp Trendyol'u dövme — hem ToS ihlali hem IP ban.
- `index/` ve `*.pdf` → `.gitignore`. Repo'ya binary girmez.
- Takıldığında sessizce rastgele seçme: hangi adım, ne yazdın, **tam hata** — yaz, sor.

## İleri (bu ödevde YOK, bilmen için)
**Hybrid search (BM25 + vektör)** · **re-ranking (cross-encoder)** · Chroma/pgvector geçişi ·
semantic chunking.

Hybrid'in tek meşru gerekçesi **exact token** aramaları: `E01`, `EP5547/90`, `AquaClean` —
embedding modelleri model numarası/hata kodu yakalamakta kötüdür. Ama T10'un metadata
filtresi + kılavuzun küçüklüğü (~92 chunk) bunu büyük ölçüde kapatıyor. Re-ranking ise
~300 chunk'lık bir korpusta marjinal, üstelik yeni model + dependency demek.

**Kural:** ikisi de T12'nin log'unda "similarity/MMR yetmiyor" **rakamla** görünmeden
eklenmez. Ölçmeden optimize etmek = hisle kod yazmak.

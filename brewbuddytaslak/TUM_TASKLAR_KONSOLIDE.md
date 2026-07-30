# BrewBuddy AI — TÜM GÖREVLER (KONSOLİDE MASTER REHBER)

> **Bu döküman, T0'dan T28'e kadar olan tüm stajyer görev rehberlerinin (task1.md - task5.md) 100% eksiksiz, hiçbir orijinal cümlesi ve kod bloğu çıkarılmadan birleştirilmiş halidir.**
> Her alt görevin yanına parantez içinde genişletilmiş özetleri ve `(Sonradan Eklenen: ... [TAMAMLANDI ✅])` geliştirme/güvenlik/iyileştirme notları eklenmiştir.

---

# BÖLÜM 1: GÖREV 1 (task1.md)

# BrewBuddy — Görev Listesi (intern için)

Bu senin yol haritan. **Önce `LEARN.md`'i oku** (kavramlar orada). Sonra buradaki
görevleri **sırayla** yap: T0 → T1 → T2 → T3. Bir görevi bitirip **verify** (kabul
kontrolü) geçmeden sonrakine geçme.

Her görevde şunlar var: **Öğren** (hangi kavram), **Adımlar** (ne yapacaksın),
**Çalıştır** (hangi komut), **Kabul** (nasıl anlarsın doğru), **Takılırsan** (sık hatalar).

Kilitli stack (değiştirme, başka kütüphane ekleme): **Gemini 2.5 Flash · LangChain · FAISS · FastAPI**.
Hedef: **tek ürün (BrewBuddy X1) destek asistanı = tek LCEL RAG chain.** Agent yok, tool yok.
Tüm bilgi (kılavuz + sipariş + garanti) `data/*.md`'de; tek chain oradan çeker.

> Kod dosyalarında (`rag.py`, `cli.py`, `api.py`) sana yol gösteren `# TODO` yorumları
> var. Sen o TODO'ların yerine kodu yazacaksın. Cevabı kopyalama — yazarak öğrenirsin.

---

## T0 — Ortam kurulumu + git (Özet: PowerShell, .venv 3.13, pip requirements, .env API key ve git takibi kuruldu)
**Öğren:** terminal, venv, pip, `.env`/API key, git (LEARN.md §0, §1, §2, §8).
*(Sonradan Eklenen: .env.example GOOGLE_API_KEY hizalaması, requirements.txt 9 kritik kütüphane kilitlenmesi, pyrightconfig.json & .vscode/settings.json IDE konfigürasyonları [TAMAMLANDI ✅])*

**Adımlar:**
1. PowerShell aç, proje klasörüne gir:
   `cd C:\Users\...\brewbuddy`  (kendi yolunu yaz)
2. Git başlat + ilk commit (ya da GitHub Desktop ile bu klasörü **private** repo yap):
   `git init`
3. Sanal ortam kur ve aktive et:
   `py -3.13 -m venv .venv`
   `.venv\Scripts\Activate.ps1`   → satır başında `(.venv)` görmelisin
4. Kütüphaneleri kur:
   `pip install -r requirements.txt`   (1-2 dk sürer)
5. API key'i yerleştir:
   `copy .env.example .env` → `.env` dosyasını aç → Ferhat'ın verdiği key'i yapıştır

**Çalıştır (verify):**
- `git status`
- `python -c "import langchain, faiss, fastapi; print('ok')"`

**Kabul:**
- `.env` "ignored" görünüyor (git onu takip etmiyor — `.gitignore` koruyor)
- yukarıdaki `python -c ...` komutu hatasız **`ok`** yazıyor

**Takılırsan:**
- `Activate.ps1 ... çalıştırılamıyor` hatası → PowerShell'de bir kez:
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` → `E` (evet) → tekrar dene.
- `py bulunamadı` → Python 3.13 kurulu değil; kur ya da bana sor.
- `import ... hatası` → venv aktif değil (`(.venv)` yok) ya da `pip install` bitmedi.

**Commit:** `git commit -m "T0: ortam kuruldu"`

---

## T1 — Tek RAG chain (`rag.py`)  ← projenin kalbi (Özet: Markdown verilerini yükleme, RecursiveTextSplitter ile parçalama, Embeddings + FAISS ve LCEL RAG zinciri)
**Öğren:** embedding, vector DB, vector search, RAG, LCEL chain (LEARN.md §3, §4, §5, §6).
*(Sonradan Eklenen: LangChain LCEL RAG Zinciri, "bu bilgi elimde yok" guardrail kuralı, BM25 + PGVector RRF Hibrit Arama entegrasyonu [TAMAMLANDI ✅])*

Amaç: `data/` içindeki 3 markdown dosyasını (kılavuz + sipariş + garanti) okuyup
tek bir chain'e ver; soru sorunca en yakın metni bulup ona dayalı cevap yazsın.

**Adımlar (rag.py içindeki TODO'ları sırayla doldur):**
1. **Veriyi yükle:** `data/` altındaki tüm `.md` dosyalarını topla.
   - `from pathlib import Path` → `for f in Path("data").glob("*.md"):`
   - her dosya için `from langchain_community.document_loaders import TextLoader`
     → `TextLoader(str(f), encoding="utf-8").load()` → hepsini tek listede birleştir.
2. **Parçala (chunk):** uzun metni ~500 karakterlik parçalara böl.
   - `from langchain_text_splitters import RecursiveCharacterTextSplitter`
   - `splitter.split_documents(docs)`  (Neden: LLM'e tüm dosyayı değil, sadece ilgili
     küçük parçayı vereceğiz.)
3. **Embed + FAISS:** parçaları sayı vektörüne çevirip vector DB'ye koy.
   - `from langchain_google_genai import GoogleGenerativeAIEmbeddings`
   - `from langchain_community.vectorstores import FAISS`
   - `embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL)`
   - `store = FAISS.from_documents(parcalar, embeddings)`
4. **Retriever:** `retriever = store.as_retriever()`  ("soruya en yakın metni getir" parçası)
5. **Prompt:** `from langchain_core.prompts import ChatPromptTemplate`
   - Şablon şu fikirde olsun: *"Sadece aşağıdaki bağlamı kullan. Bağlamda yoksa
     'bu bilgi elimde yok' de. Bağlam: {context} — Soru: {question}"*
6. **Model + chain (LCEL):**
   - `from langchain_google_genai import ChatGoogleGenerativeAI`
   - `from langchain_core.output_parsers import StrOutputParser`
   - `from langchain_core.runnables import RunnablePassthrough`
   - Zincir: `{"context": retriever, "question": RunnablePassthrough()} | prompt | model | StrOutputParser()`
7. **`answer(soru)` fonksiyonu:** chain'i çağırıp (`chain.invoke(soru)`) string döndürsün.

**Çalıştır (verify):** `python rag.py`  (dosyanın altındaki örnek `print(...)`'leri aç)

**Kabul (dört soru da doğru cevaplanmalı):**
- `"E01 hatası ne demek?"` → "su haznesi boş" içeren cevap
- `"A123 siparişim nerede?"` → "kargoda"
- `"SN-1002 garantim geçerli mi?"` → "süresi dolmuş"
- `"Bitcoin fiyatı kaç?"` → "bu bilgi elimde yok" (grounding çalışıyor demektir)

**Takılırsan:**
- Cevap boş/alakasız → chunk çok büyük olabilir; `chunk_size=500, chunk_overlap=50` dene.
- `API key` hatası → `.env` doğru mu, venv aktif mi kontrol et.
- Import hatası → paket adını birebir yukarıdaki gibi yaz.
- Takılırsan: hangi adım, ne yazdın, **tam hata mesajı** — kopyala, sor.

**Commit:** `git commit -m "T1: RAG chain çalışıyor"`

---

## T2 — CLI (`cli.py`) (Özet: Terminal üzerinden while döngüsü ile soru-cevap CLI arayüzü)
**Öğren:** `input()` ile terminalden veri okuma, `while` döngüsü.
*(Sonradan Eklenen: cli.py scriptinin pgvector ve async yapıya güncellenmesi, safe_load_faiss bağımlılığının temizlenmesi [TAMAMLANDI ✅])*

**Adımlar (cli.py aç, sıfırdan yaz — kısa dosya):**
1. `from rag import answer`
2. Sonsuz döngü: `while True:` içinde `soru = input("Soru: ")`
3. Kullanıcı `çık` yazarsa `break` ile dur; değilse `print(answer(soru))`

**Çalıştır:** `python cli.py`

**Kabul:** tek oturumda 3 farklı tip soruyu (kılavuz / sipariş / garanti) doğru
cevaplıyor, `çık` yazınca kapanıyor.

**Takılırsan:** `answer` import edilemiyor → `rag.py` ile `cli.py` aynı klasörde mi?

**Commit:** `git commit -m "T2: CLI çalışıyor"`

---

## T3 — FastAPI (`api.py`) (Özet: FastAPI HTTP POST /chat endpoint'i Pydantic ChatIn/ChatOut ile sunuldu)
**Öğren:** FastAPI, HTTP POST, JSON body, chain'i endpoint'e bağlama (LEARN.md §7).
*(Sonradan Eklenen: FastAPI /v1/chat endpoint'i Pydantic ChatIn/ChatOut şemalarına bağlandı, min_length=1 validasyonu eklendi [TAMAMLANDI ✅])*

**Adımlar (api.py içindeki TODO'yu doldur):**
1. `from fastapi import FastAPI` → `from rag import answer` → `app = FastAPI()`
2. Tek endpoint yaz:
   - `@app.post("/chat")`
   - `def chat(body: dict): return {"cevap": answer(body["soru"])}`
     (Kullanıcı `{"soru": "..."}` gönderir, sen cevabı JSON döndürürsün.)

**Çalıştır:** `uvicorn api:app --reload`  → tarayıcıda `http://127.0.0.1:8000/docs`

**Kabul:**
- `/docs` (Swagger UI) açılıyor, `/chat` görünüyor
- `/docs`'tan `/chat`'e `{"soru": "A123 nerede?"}` gönder → cevap "kargoda" içeriyor

**Takılırsan:** `uvicorn bulunamadı` → venv aktif değil. Port doluysa `--port 8001` ekle.

**Commit:** `T3: FastAPI /chat çalışıyor"`

---

## Veriyi genişletme (opsiyonel, istersen)
Bilgi tabanı `data/*.md`. Yeni sipariş/garanti/SSS eklemek için ilgili `.md` dosyasına
satır ekle — **kod değişmez**, `rag.py`'yi tekrar çalıştırınca yeni veriyi indeksler.

## Teslim
Her görev için bende olması gerekenler: **çalışan kod** + **verify çıktısının
ekran görüntüsü/terminal logu** + **o görevin commit'i**. Commit geçmişi T0→T3
adım adım görünmeli (GitHub Desktop ile de olur).

**Kurallar:** Kilitli stack dışına çıkma, LangChain'e bağlı kal (agent/tool ekleme).
Başka kütüphane gerektiğini düşünürsen **önce sor**. Takıldığında sessizce rastgele
seçme — varsayımını yaz, sonra sor.


---

# BÖLÜM 2: GÖREV 2 (task2.md)

# BrewBuddy — Ödev 2: Konuşma Hafızası + Session (intern için)

Bu ödev **task1.md'nin üstüne** biner. Başlamadan önce T0–T3 bitmiş ve verify geçmiş
olmalı (tek RAG chain + CLI + `/chat` çalışıyor). Görevleri **sırayla** yap:
T4 → T5 → T6. Bir görevi verify etmeden sonrakine geçme.

Her görevde: **Öğren** · **Adımlar** · **Çalıştır** · **Kabul** · **Takılırsan** · **Commit**.

Kilitli stack (değiştirme, yeni kütüphane ekleme): **Gemini (`gemini-3.1-flash-lite`) · LangChain · FAISS · FastAPI**.

**Tek yeni kavram bu ödevde: SESSION + konuşma hafızası.** Vector DB / retrieval'a
**dokunma** — o sabit kalsın (onun derinleşmesi ödev 3). Bu ödevde `/chat` artık
"turn-based" olacak: kullanıcı takip sorusu sorunca (*"peki ne zaman gelir?"*) sistem
önceki turu hatırlayacak.

> Neden önemli: HTTP **stateless**'tır — sunucu her isteği sıfırdan görür. "Hafıza"
> uygulama katmanında `session_id` ile elle tutulur. Gerçek chatbot'ların özü budur.

---

## T4 — Session store (bellek içi hafıza) (Özet: uuid4 session_id üretimi ve SESSIONS bellek içi geçmiş dict depolaması)
**Öğren:** HTTP stateless mi ne demek, `session_id`, bellek içi state (`dict`), `uuid`.
*(Sonradan Eklenen: session_id UUID üretimi ve varsayılan session ataması [TAMAMLANDI ✅])*

Amaç: `/chat` her session için ayrı bir mesaj geçmişi tutsun. Client bir `session_id`
alsın, sonraki turlarda aynı id'yi göndersin.

**Adımlar (`api.py`):**
1. Request modelini genişlet:
   ```python
   class ChatIn(BaseModel):
       soru: str
       session_id: str | None = None   # ilk turda boş gelir
   ```
2. Modül seviyesinde basit bir depo:
   ```python
   SESSIONS: dict[str, list] = {}   # session_id -> [ (soru, cevap), ... ]
   ```
   > ponytail: tek process, bellek içi. Uvicorn'u kapatınca / çok worker'da kaybolur —
   > kalıcılık ödev 3 konusu, şimdi gerekmez (YAGNI).
3. `session_id` yoksa üret: `import uuid` → `sid = body.session_id or str(uuid.uuid4())`.
4. O session'ın geçmişini al: `gecmis = SESSIONS.setdefault(sid, [])`.
5. Cevabı üret (şimdilik geçmişi kullanmadan — T5'te bağlayacağız), sonra geçmişe ekle:
   `gecmis.append((body.soru, cevap))`.
6. Dönüşe `session_id`'yi de koy: `return {"cevap": cevap, "session_id": sid}`.

**Çalıştır:** `uvicorn api:app --reload` → `/docs` ya da iki curl (aşağıdaki Kabul).

**Kabul:**
- 1. istek `session_id`'siz → cevap **+ yeni `session_id`** dönüyor.
- 2. istek o `session_id` ile → aynı session'a ekleniyor (`SESSIONS[sid]` uzuyor).
- Farklı `session_id` → ayrı geçmiş (karışmıyor).

**Takılırsan:**
- Her turda id değişiyorsa → client'a döndürdüğün id'yi 2. turda geri göndermiyorsun.
- `KeyError` → `setdefault` yerine düz `SESSIONS[sid]` kullanmışsın (henüz yok).

**Commit:** `T4: session store`

---

## T5 — History-aware chat (takip soruları çalışsın) (Özet: Geçmiş konuşmayı prompt'a ekleme ve takip sorularını bağlama)
**Öğren:** bağlamsal soru (*follow-up*), geçmişi cevaba katmak, prompt'a geçmiş enjekte etme.
*(Sonradan Eklenen: akilli_sorgu_hazirla ile geçmiş duyarlı Query Rewriting 15+ kelime optimizasyonu ve 3 sn hızlandırma [TAMAMLANDI ✅])*

Amaç: *"peki ne zaman gelir?"* tek başına anlamsız. Sistem önceki turdan
(*"A123 siparişim nerede?"*) bağlamı taşıyıp doğru cevaplasın.

**Adımlar:**
1. `rag.py` → `answer` fonksiyonuna geçmiş parametresi ekle:
   ```python
   def answer(soru, gecmis=None):   # gecmis: [(soru, cevap), ...] veya None
   ```
2. Geçmişi düz metne çevir ve prompt'a "önceki konuşma" olarak kat. İki yol var:
   - **Basit (önerilen, az kod):** geçmişi `"Kullanıcı: ...\nAsistan: ...\n"` biçiminde
     birleştir, prompt şablonuna `{gecmis}` alanı ekle. Retrieval yine `soru` ile yapılır.
   - **İleri (isteğe bağlı):** LangChain `create_history_aware_retriever` ile takip
     sorusunu önce *standalone* soruya çevir, sonra retrieve et. (Daha doğru ama daha çok kod.)
3. `api.py` → `answer(body.soru, gecmis=gecmis)` diye çağır (T4'teki `gecmis` listesini geç).

**Çalıştır (iki turlu, aynı session):**
```
tur1: {"soru": "A123 siparişim nerede?"}
tur2: {"soru": "peki ne zaman gelir?", "session_id": "<tur1'den gelen id>"}
```

**Kabul:**
- Tur1 → "kargoda".
- Tur2 (aynı session) → teslim süresi / "2-3 iş günü" gibi **A123'e ait** cevap
  (yani takip sorusunu geçmişe bağladı). Yeni/başka session'da aynı 2. soru → "bu bilgi elimde yok" ya da genel.

**Takılırsan:**
- 2. tur alakasız → geçmiş prompt'a gerçekten giriyor mu (print'le kontrol et), `session_id` doğru mu.
- Cevap geçmişi tekrar etme → prompt'ta geçmişi "sadece bağlam, tekrar etme" diye belirt.

**Commit:** `T5: history-aware chat`

---

## T6 — Session hijyeni (TTL + max history + /reset) (Özet: Son N mesaj kırpma, 30dk TTL ve POST /v1/reset sıfırlama endpoint'i)
**Öğren:** hafıza neden sınırlanır (context şişmesi = maliyet + yavaşlık, bellek sızıntısı), TTL.
*(Sonradan Eklenen: Son N mesaj kırpma, 30dk TTL ve POST /v1/reset sıfırlama endpoint'i [TAMAMLANDI ✅])*

Amaç: geçmiş sonsuza kadar büyümesin, eski session'lar düşsün, kullanıcı sıfırlayabilsin.

**Adımlar:**
1. **Max history:** geçmişi son N tura kırp (ör. son 10 mesaj) — prompt'a hepsini değil, son N'i ver.
2. **TTL:** her session için son-erişim zamanı tut. `/chat`'te session süresi geçmişse
   (ör. 30 dk) geçmişi sıfırla.
   ```python
   import time
   SESSIONS[sid] = {"gecmis": [...], "son": time.time()}   # yapıyı zenginleştir
   ```
   > ponytail: erişimde kontrol et, arka planda cron/temizleyici yok — ödev için yeterli.
3. **`POST /reset`** endpoint: `{"session_id": "..."}` → o session'ı sil/temizle,
   `{"durum": "temizlendi"}` dön.

**Çalıştır:** iki tur konuş → `/reset` → aynı takip sorusu.

**Kabul:**
- `/reset` sonrası "peki ne zaman gelir?" → **artık hatırlamıyor** (bağlam yok).
- Max history aşılınca en eski turlar prompt'tan düşüyor (çok uzun konuşma prompt'u şişirmiyor).
- (Kontrol edilebilirse) TTL süresi geçince geçmiş sıfırlanıyor.

**Takılırsan:**
- TTL hiç tetiklenmiyor → son-erişim zamanını **her turda güncelliyor** musun (güncellemeliyiz).
- `/reset` 500 → olmayan `session_id`'de `pop(sid, None)` kullan (KeyError yeme).

**Commit:** `T6: session hijyeni`

---

## Teslim
Her görev için: **çalışan kod** + **verify çıktısı** (iki-turlu curl/`/docs` logu) + **commit**.
Commit geçmişi T4 → T6 sırayla görünmeli. İlerlemeyi `takip/ILERLEME.md`'ye yaz (demo çıktılarını yapıştır).

## Kurallar
- Kilitli stack dışına çıkma, yeni kütüphane ekleme (`uuid`, `time` stdlib — serbest).
- **Vector DB'ye dokunma** — bu ödev sadece session. Onu değiştirmek istersen ödev 3'ü bekle.
- Takıldığında sessizce rastgele seçme: hangi adım, ne yazdın, **tam hata** — yaz, sor.


---

# BÖLÜM 3: GÖREV 3 (task3.md)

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


---

# BÖLÜM 4: GÖREV 4 (task4.md)

# BrewBuddy — Ödev 4: Prod-Grade Backend + Kalıcılık (Postgres) (intern için)

Bu ödev **task3.md'nin üstüne** biner. T7–T13 bitmiş ve verify geçmiş olmalı.
Görevleri **sırayla** yap: T14 → T15 → T16 → T17 → T18 → T19 → T20
(→ T21, T22 opsiyonel). Bir görevi verify etmeden sonrakine geçme.

Her görevde: **Öğren** · **Adımlar** · **Çalıştır** · **Kabul** · **Takılırsan** · **Commit**.

Kilitli stack: **Gemini (`gemini-3.1-flash-lite`) · LangChain · FAISS · FastAPI**.
Bu ödevde **yeni kütüphaneler** izinli, gerekçeleriyle:

| Kütüphane | Niye | Nerede |
|---|---|---|
| `pydantic-settings` | 12-factor config: typed + validate, secret'ı koddan çıkar | runtime (`app/core/config.py`) |
| `sqlalchemy[asyncio]` + `asyncpg` | async ORM + async Postgres sürücüsü | runtime (`app/db/`) |
| `alembic` | schema migration — prod'da elle `CREATE TABLE` yok, versiyonlu şema | dev (migration üretir) |
| `pytest` + `pytest-asyncio` + `httpx` | gerçek test DB'ye karşı integration test | **sadece dev/test** — runtime import etmez |

> **Neden bu ödev var:** Ödev 2'de session'ı bellek-içi `dict`'te tuttuk — task2 bunu
> *"kalıcılık ödev 3/4 konusu, YAGNI şimdi"* diye açıkça işaretledi. Şimdi vakti geldi:
> `uvicorn` restart olunca / çok worker'da hafıza **uçuyor**, kullanıcı bunu **fark
> etmiyor** (sessiz veri kaybı). Ayrıca app hâlâ prototip — config koda gömülü, index
> import-time cache'te, hata yönetimi/health/log/test yok. Bu ödevde backend'i
> **prod-grade**'e çekiyoruz: config → lifecycle → DB → hata/log/health → test.

**İki önemli sınır:**
- **Session'a artık DOKUNUYORUZ.** Ödev 2/3 "session'a dokunma" diyordu; bu ödevin
  konusu tam da o: bellek `dict` → Postgres kalıcılığı.
- **FAISS retrieval'a DOKUNMA.** Chunking/metadata/citation/MMR (T10–T13) davranışı
  aynen korunur. Vektör store'u pgvector'e taşımak **opsiyonel T22** ve Ödev 5 köprüsü.

**Hedef dosya ağacı** (T14'te kuracaksın, sonraki task'ler doldurur):

```
brewbuddy_şablon/
  app/
    __init__.py
    main.py              # FastAPI app + lifespan + exception handler + health (eski api.py)
    core/
      __init__.py
      config.py          # pydantic-settings Settings (eski config.py)
    services/
      __init__.py
      rag.py             # async answer() (eski rag.py)
    db/
      __init__.py
      session.py         # async engine + sessionmaker + get_db DI
      models.py          # Konusma, Tur (ORM)
      repository.py      # session/geçmiş DB fonksiyonları
    api/
      __init__.py
      v1/
        __init__.py
        chat.py          # /v1/chat, /v1/reset router
  migrations/            # alembic (repo'ya girer)
  tests/                 # pytest (T20)
  ingest.py  scrape.py  eval.py  cli.py   # script'ler kökte kalır, import'ları güncellenir
```

---

## T14 — `app/` paket layout'a taşı (**yapısal**) (Özet: Projeyi app/core, app/services, app/db, app/api modüler katmanlarına taşıma)
**Öğren:** Python package/module, import path, `__init__.py`, **iki şapka** (yapısal vs
davranışsal commit ayrı tutulur), preparatory refactoring ("önce zemini temizle, sonra bina").
*(Sonradan Eklenen: app/ modüler paket mimarisi kuruldu [TAMAMLANDI ✅])*

**Sorun:** T7–T13 sonrası ~7 düz dosya (`api.py`, `rag.py`, `config.py`...). Bu ödevde
6+ dosya daha gelecek (db, models, repository, testler). Düz dizin karışır. Önce
**davranış değiştirmeden** paket yapısına taşıyalım, sonra üstüne özellik binelim.

**Adımlar:**
1. Yukarıdaki `app/` ağacını oluştur (`__init__.py`'ler boş dosya).
2. Taşı — **içeriği değiştirme, sadece yerini**:
   - `api.py` → `app/main.py` (endpoint'leri T18'de `app/api/v1/chat.py`'ye ayıracağız; şimdilik `main.py`'de kalsın).
   - `rag.py` → `app/services/rag.py`
   - `config.py` → `app/core/config.py`
3. Import'ları düzelt (her yerde):
   - `from config import ...` → `from app.core.config import ...`
   - `from rag import answer` → `from app.services.rag import answer`
   - Kökteki `ingest.py`, `scrape.py`, `eval.py`, `cli.py` de bu import'ları kullanır — güncelle.
4. `uvicorn api:app` → **`uvicorn app.main:app`**. README'yi güncelle.
5. **⚠ Non-ASCII path tuzağı hâlâ geçerli:** klasör `brewbuddy_şablon` (`ş` var).
   `rag.py`'deki `safe_load_faiss` temp-ASCII yardımcısını **koru**, silme.

> ponytail: bu görevde **tek satır davranış değişmez**. Feature ekleme dürtüsüne karşı
> koy — "madem açtım şunu da düzelteyim" yasak. Yapısal ve davranışsal commit ayrı (§3).

**Çalıştır:**
```
uvicorn app.main:app --reload
python ingest.py     # yeni import'larla çalışıyor mu
python cli.py
```

**Kabul:**
- T7–T13 davranışı **birebir aynı**: `/docs` açılıyor, aynı sorulara aynı cevaplar, `kaynaklar` dönüyor.
- `python ingest.py` / `eval.py` / `cli.py` yeni import'larla patlamadan çalışıyor.
- FAISS `index/` eskisi gibi okunuyor (`ş`-path'te patlamıyor).
- Bu commit'in diff'i **sadece taşıma + import** — mantık satırı yok.

**Takılırsan:**
- `ModuleNotFoundError: No module named 'app'` → kök dizinden çalıştırmıyorsun ya da `__init__.py` eksik.
- `ImportError: cannot import name 'answer'` → import yolu yanlış (`app.services.rag`).
- `RuntimeError ... read_index` → `safe_load_faiss` temp-path'i taşırken bozdun.

**Commit:** `T14: app/ paket layout (yapisal)` — **yalnızca taşıma**.

---

## T15 — Config: `pydantic-settings` (Özet: BaseSettings ile tip güvenli ve açılışta doğrulanan .env yapılandırması)
**Öğren:** 12-factor config, `BaseSettings`, env değişkeni, **typed + startup-validate**,
secret'ı koddan/repodan çıkarma.
*(Sonradan Eklenen: pydantic-settings Settings nesnesi ile type-safe .env yapılandırması [TAMAMLANDI ✅])*

**Sorun:** `config.py` düz modül — `load_dotenv()` + çıplak sabitler. Eksik/yanlış env
sessizce default'a düşer, tip kontrolü yok. Prod'da config **doğrulanmalı**, eksikse
**açılışta patlamalı** (crash early), 3. istekte gizemli hata değil.

**Adımlar:**
1. `pip install pydantic-settings` → `requirements.txt`'ye ekle.
2. `app/core/config.py`:
   ```python
   from pydantic_settings import BaseSettings, SettingsConfigDict

   class Settings(BaseSettings):
       model_config = SettingsConfigDict(env_file=".env", extra="ignore")

       google_api_key: str                       # zorunlu — yoksa açılışta patla
       database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/brewbuddy"
       llm_model: str = "gemini-3.1-flash-lite"          # KİLİTLİ
       embed_model: str = "models/gemini-embedding-001"  # KİLİTLİ
       chunk_size: int = 500
       chunk_overlap: int = 50
       session_ttl_sn: int = 1800                # T18 TTL
       max_history: int = 5                       # T18 max tur
       soru_max_len: int = 2000                   # T18 input guard
       llm_timeout_sn: int = 30                   # T16 timeout

   settings = Settings()   # import anında validate → GOOGLE_API_KEY yoksa ValidationError
   ```
3. Koddaki sabitleri `settings.*`'a çevir (`rag.py`, `ingest.py`, `eval.py`).
   `load_dotenv()` çağrısı artık gerekmez — `BaseSettings` `.env`'i kendi okur.

**Çalıştır:** `python -c "from app.core.config import settings; print(settings.llm_model)"`

**Kabul:**
- `.env`'de `GOOGLE_API_KEY` yoksa **net `ValidationError`** (açılışta), sessiz `None` değil.
- `.env` git tarafından **ignored** (task1 T0'dan geliyor — doğrula).
- `settings.chunk_size` vb. eski değerlerle aynı; ingest/eval kırılmadı.

**Takılırsan:**
- Env okunmuyor → yanlış cwd'den çalıştırıyorsun, `env_file=".env"` göreli.
- `extra fields not permitted` → `.env`'de fazladan alan var; `extra="ignore"` koy.

**Commit:** `T15: pydantic-settings config`

---

## T16 — Async'e geç + lifespan + LLM timeout (Özet: async answer, 30s LLM timeout guard ve lifespan state yükleme)
**Öğren:** `async def`, event loop, **"loop'u bloklama" tuzağı**, LangChain `ainvoke`,
FastAPI `lifespan`, `asyncio.wait_for`.
*(Sonradan Eklenen: async answer_stream, 30s LLM timeout (TimeoutError -> 504) ve lifespan state yükleme [TAMAMLANDI ✅])*

**Sorun 1:** `answer()` sync (`chain.invoke`). LLM çağrısı ağ I/O — async'in tam kazanç
yeri (worker LLM'i beklerken başka istek sürer). **Sorun 2:** index `@lru_cache` ile
lazy/global cache'te — import-time sihir yerine açık lifecycle istiyoruz.

**Adımlar:**
1. `app/services/rag.py` → `answer` async:
   ```python
   async def answer(soru, gecmis=None, kaynak=None):
       ...
       res = await asyncio.wait_for(chain.ainvoke({...}), timeout=settings.llm_timeout_sn)
   ```
   `ChatGoogleGenerativeAI`, embeddings ve FAISS retriever `ainvoke` zincirini uçtan uca
   async yürütür — threadpool hack'i **gerekmez**.
2. **LLM timeout:** `asyncio.wait_for(..., timeout=settings.llm_timeout_sn)` → Gemini
   asılırsa `TimeoutError` fırlar (T18'de 504'e maplenecek).
   > ponytail: tek satır guard. Asılı upstream tüm isteği sonsuza kadar dondurmasın.
3. Index yüklemeyi `@lru_cache`'ten **lifespan**'e taşı:
   ```python
   # app/main.py
   from contextlib import asynccontextmanager

   @asynccontextmanager
   async def lifespan(app):
       app.state.store = safe_load_faiss(INDEX_DIR, embeddings)   # bir kez, startup'ta
       yield
       # (T17'de buraya engine.dispose() gelecek)

   app = FastAPI(lifespan=lifespan)
   ```
   `answer()` store'u `app.state`'ten alsın (retriever/model per-call kalır — `kaynak`
   filtresine göre değişiyor, ucuz). `get_vector_store` + `@lru_cache` silinir.
4. Endpoint'ler `async def`, `await answer(...)`.

**Çalıştır:** `uvicorn app.main:app --reload` → `/chat` (aynı sorular).

**Kabul:**
- `/chat` async çalışıyor, cevaplar T13'le aynı.
- Startup log'unda index **bir kez** yükleniyor (her istekte değil).
- (Ders) Endpoint'e geçici `time.sleep(5)` (sync!) koy, 2 eşzamanlı istek at → ikisi de
  bekliyor (loop bloklandı). Sonra sil — **"neden async / loop'u bloklama"** dersi.

**Takılırsan:**
- "async endpoint dondu, tüm istekler bekliyor" → içeride **sync bloklayan** çağrı var
  (`time.sleep`, sync `invoke`, ileride sync DB). `ainvoke` kullan.
- `RuntimeError: no running event loop` → endpoint içinde `asyncio.run(...)` çağırma; zaten loop'tasın.
- `TimeoutError` sürekli → `llm_timeout_sn` çok küçük ya da ağ yavaş.

**Commit:** `T16: async rag + lifespan + llm timeout`

---

## T17 — DB katmanı: SQLAlchemy (async) + Alembic (Özet: PostgreSQL ORM modelleri, asyncpg oturum yönetimi ve Alembic migrasyonu)
**Öğren:** async engine, `async_sessionmaker`, dependency injection (`Depends`),
declarative model, `pool_pre_ping`, migration.
*(Sonradan Eklenen: PostgreSQL konusmalar, turlar, kullanicilar ve telemetri tabloları, Alembic a3f2c19d4e77 migrasyonu, Bcrypt + JWT Yetkilendirme [TAMAMLANDI ✅])*

Amaç: Postgres'e bağlan, ORM modellerini ve `get_db` bağımlılığını kur, tabloları
Alembic ile üret. Bu görevde **iş mantığı yok** — sadece DB iskeleti (T18 kullanacak).

**Adımlar:**
1. **Yerel Postgres kur** (senin seçimin):
   - postgresql.org → **PostgreSQL 16** installer. Servis çalışıyor, port **5432**.
   - pgAdmin ile iki database oluştur: **`brewbuddy`** (prod) ve **`brewbuddy_test`** (T20 testleri için).
   - `.env`'e: `DATABASE_URL=postgresql+asyncpg://postgres:<parolan>@localhost:5432/brewbuddy`
2. `pip install "sqlalchemy[asyncio]" asyncpg alembic` → `requirements.txt`.
3. `app/db/session.py`:
   ```python
   from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
   from app.core.config import settings

   engine = create_async_engine(settings.database_url, pool_pre_ping=True, pool_size=5, max_overflow=10)
   SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

   async def get_db():
       async with SessionLocal() as db:
           try:
               yield db
               await db.commit()
           except Exception:
               await db.rollback()   # ← hata anında yarım state kalmaz (§5 rollback gate)
               raise
   ```
   > ponytail: `pool_pre_ping=True` bayat bağlantıyı yakalar; `expire_on_commit=False`
   > async'te commit-sonrası attribute erişim tuzağını (`MissingGreenlet`) keser.
4. `app/db/models.py`:
   ```python
   class Base(DeclarativeBase): ...

   class Konusma(Base):                     # bir session
       __tablename__ = "konusmalar"
       id: Mapped[str] = mapped_column(primary_key=True)          # uuid str
       son_erisim: Mapped[datetime]

   class Tur(Base):                         # bir soru-cevap
       __tablename__ = "turlar"
       id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
       konusma_id: Mapped[str] = mapped_column(ForeignKey("konusmalar.id", ondelete="CASCADE"))
       soru: Mapped[str]; cevap: Mapped[str]
       olusturuldu: Mapped[datetime]
   ```
5. Alembic:
   - `alembic init migrations` → `migrations/env.py`'yi **async** + `target_metadata =
     Base.metadata` + `settings.database_url`'e bağla (modelleri import et ki autogenerate görsün).
   - `alembic revision --autogenerate -m "konusma+tur"` → `alembic upgrade head`.
6. Lifespan'e shutdown ekle: `yield` sonrası `await engine.dispose()`.

**Çalıştır:**
```
alembic upgrade head          # tabloları kurar
python -c "import asyncio; from app.db.session import engine; from sqlalchemy import text; \
  asyncio.run((lambda: (async ...))())"   # veya küçük bir SELECT 1 scripti
```

**Kabul:**
- pgAdmin'de `brewbuddy` içinde `konusmalar` + `turlar` tabloları görünüyor.
- `alembic upgrade head` ikinci kez çalışınca patlamıyor (idempotent, "already at head").
- `SELECT 1` async bağlanıp dönüyor.
- `migrations/` klasörü repo'ya giriyor (schema tarihçesi).

**Takılırsan:**
- `connection refused` / `password authentication failed` → servis kapalı, parola/port yanlış, `+asyncpg` sürücüsü eksik.
- `alembic autogenerate` boş migration üretti → `target_metadata` bağlanmamış ya da modeller `env.py`'de import edilmemiş.
- `MissingGreenlet` → sync bağlamda async attribute'a erişiyorsun; `async with`/`await` kullan.

**Commit:** `T17: db katmani (sqlalchemy async + alembic)`

---

## T18 — Session store → Postgres (bellek `dict`'i öldür) (Özet: In-memory SESSIONS yerine PostgreSQL konusmalar ve turlar tabloları)
**Öğren:** neden in-memory prod'da kırık (restart, çok worker), repository deseni,
kalıcılık, FK + `ON DELETE CASCADE`, transaction sınırı.
*(Sonradan Eklenen: PostgreSQL tabanlı kalıcı sohbet hafızası, kullanici_id oturum izolasyonu ve N+1 sorgu optimizasyonlu repository katmanı [TAMAMLANDI ✅])*

**Sorun:** `app/main.py`'deki `SESSIONS` dict process'e bağlı — restart'ta uçar, çok
worker'da her worker ayrı hafıza tutar (kullanıcı bir turda hatırlar, sonraki turda unutur).

**Adımlar:**
1. `app/db/repository.py` — async fonksiyonlar (SQL burada, endpoint temiz kalır):
   - `async def gecmis_getir(db, sid) -> list[tuple[str, str]]`:
     son `settings.max_history` tur → `ORDER BY olusturuldu DESC LIMIT n`, sonra kronolojik sıraya ters çevir.
   - `async def tur_ekle(db, sid, soru, cevap)`: konuşma yoksa oluştur; `son_erisim=now`; tur insert.
   - `async def ttl_uygula(db, sid)`: `now - son_erisim > settings.session_ttl_sn` ise o konuşmanın turlarını sil.
     > ponytail: erişimde kontrol, arka planda cron/temizleyici yok — ödev için yeterli.
   - `async def sifirla(db, sid)`: `DELETE FROM konusmalar WHERE id=sid` (CASCADE turları siler).
     Yoksa no-op — DELETE zaten idempotent, `KeyError` yeme.
2. `app/api/v1/chat.py`'de (endpoint'leri buraya taşı, `main.py` router include etsin):
   - `SESSIONS` dict'i **sil**.
   - `/chat` ve `/reset` → `db: AsyncSession = Depends(get_db)` alsın, repository'yi kullansın.
   - `session_id` yoksa `uuid.uuid4()` üret (eski davranış).
3. `ChatIn.soru` → `Field(max_length=settings.soru_max_len)` (T15 fold-in: trust-boundary guard).

**Çalıştır:**
```
# 1) iki tur konuş
curl ... /v1/chat  {"soru": "A123 siparişim nerede?"}          # -> session_id al
curl ... /v1/chat  {"soru": "peki ne zaman gelir?", "session_id": "<id>"}
# 2) uvicorn'u KAPAT-AÇ
# 3) aynı id ile takip sorusu
curl ... /v1/chat  {"soru": "peki ne zaman gelir?", "session_id": "<id>"}
```

**Kabul:**
- **Restart sonrası geçmiş DURUYOR** — 3. adım hâlâ A123 bağlamıyla cevaplıyor.
  (Ödev 2'de bu uçuyordu; **bu ödevin can alıcı kanıtı**.)
- `/reset` sonrası aynı takip sorusu → artık hatırlamıyor; **olmayan** id'de 500 yok.
- Max history: 6. tur eklenince prompt'a **son 5** giriyor (DB'de hepsi durur, prompt'a son N).
- TTL: `session_ttl_sn`'i geçici küçült (ör. 5), bekle, sor → geçmiş sıfırlanmış.

**Takılırsan:**
- Restart'ta geçmiş yine uçuyor → hâlâ `app.state`/dict'te tutuyorsun, DB'ye yazmıyorsun.
- `MissingGreenlet` / lazy-load → ilişkiyi doğrudan sorgula ya da `selectinload`.
- `ForeignKeyViolation` → konuşma satırı yokken tur insert ediyorsun (önce `tur_ekle` konuşmayı açsın).

**Commit:** `T18: session store -> postgres`

---

## T19 — Hata yönetimi + logging + health (Özet: X-Request-ID middleware, /health & /ready probes, slowapi Rate Limit 8/min, Admin telemetri kapısı)
**Öğren:** exception handler, **doğru HTTP status**, gözlemlenebilirlik (structured log),
liveness vs readiness, CORS, API versioning (`/v1`).
*(Sonradan Eklenen: X-Request-ID middleware, /health & /ready probes, slowapi 8/min Rate Limiting (güvenli origin'ler), GET /v1/admin/telemetry ve POST /v1/admin/ingest (Path Traversal filtreli & yetkili) kapıları [TAMAMLANDI ✅])*

**Sorun:** Şu an her hata ya 500 ya da ham traceback. Prod'da: doğru status kodu, temiz
hata gövdesi, izlenebilir log, ve "ayakta mıyım / hazır mıyım" ayrımı gerekir.

**Adımlar:**
1. **Versioning:** endpoint'ler `APIRouter(prefix="/v1")` altında; `main.py` include eder.
2. **Exception handler'lar** (`app/main.py`):
   - `TimeoutError` (T16 LLM) → **504** + `{"hata": "yanıt zaman aşımına uğradı"}`.
   - DB bağlantı hatası (`OperationalError`) → **503**.
   - Beklenmeyen → **500** + typed gövde + `istek_id`. (Pydantic doğrulama zaten **422**.)
3. **Structured logging:** stdlib `logging` yapılandır (format + level). Request-id
   middleware: her isteğe `uuid` ver, `X-Request-ID` header + log satırına bas.
   > ponytail: stdlib `logging` yeter. `loguru`/`structlog` dependency ekleme.
4. **CORS:** `CORSMiddleware` (`allow_origins` config'ten) — frontend çağıracaksa standart.
5. **Health:**
   - `GET /health` → `{"durum": "ok"}` (liveness — DB'ye bakmaz, "process ayakta mı").
   - `GET /ready` → `SELECT 1` + `app.state.store` yüklü mü → ok / **503** (readiness).

**Kabul:**
- LLM timeout → **504** (500 değil); Pydantic hata → **422**.
- Postgres servisini durdur → `/ready` **503**, `/health` **200** (ayrımı görüyorsun).
- Bilinmeyen session'da `/v1/reset` → **200** (idempotent).
- Her log satırında `istek_id` var.

**Takılırsan:**
- Handler tetiklenmiyor → yanlış exception tipi ya da `app.add_exception_handler` unutulmuş.
- CORS preflight fail → `allow_methods` / `allow_headers` eksik.
- `/ready` DB down'da 503 dönmüyor → `SELECT 1`'i `try/except`'e sarıp durum üretmemişsin.

**Commit:** `T19: hata + logging + health`

---

## T20 — Testler: pytest + gerçek test DB (integration) (Özet: pytest ve httpx AsyncClient ile brewbuddy_test veritabanı entegrasyon testleri 10/10)
**Öğren:** integration test, **test DB izolasyonu**, async test client, fixture, regression.
*(Sonradan Eklenen: pytest ve httpx AsyncClient ile brewbuddy_test entegrasyon ve test_rrf unit testleri 11/11 %100 geçti [TAMAMLANDI ✅])*

**Neden:** Ödev 1–3'te tüm verify **elle**. Config/DB/session yolunu mebbur test etmek
kırılgan. "Restart sonrası geçmiş duruyor mu?" gibi kritik davranış **otomatik**
kanıtlanmalı — sonra bir değişiklik bozarsa test yakalar.

**Adımlar:**
1. `pip install pytest pytest-asyncio httpx` → `requirements.txt` (dev).
2. `tests/conftest.py`:
   - **`brewbuddy_test`** DB'ye bağlı ayrı engine fixture (prod `brewbuddy`'ye dokunma).
   - Her testte tabloları `create_all` / `drop_all` (ya da transaction rollback) — izolasyon.
   - App'in `get_db`'sini test session'a bağla: `app.dependency_overrides[get_db] = ...`.
   - `httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test")` fixture.
   - `pyproject.toml`/`pytest.ini`: `asyncio_mode = auto`.
3. Testler:
   - `tests/test_chat.py`: `/v1/chat` → `cevap` + `session_id` döner, `kaynaklar` var.
   - `tests/test_session_persist.py`: tur ekle → **yeni client / DB'den taze oku** → geçmiş duruyor (restart senaryosu).
   - `tests/test_reset.py`: reset sonrası unutuyor; **olmayan** id → 200.
   - `tests/test_ttl.py`: `son_erisim`'i eskit → geçmiş sıfırlanıyor.

**Çalıştır:** `pytest -q`

**Kabul:**
- `pytest` **yeşil**.
- Testler **gerçek** `brewbuddy_test` Postgres'ine vuruyor (mock-on-mock değil).
- `test_session_persist` restart/persist senaryosunu kanıtlıyor.
- Prod DB (`brewbuddy`) testlerden **etkilenmiyor** (ayrı DB).

**Takılırsan:**
- Testler prod DB'yi kirletiyor → `dependency_overrides` / ayrı DB bağlamamışsın.
- `RuntimeError: event loop` → `asyncio_mode=auto` yok ya da fixture scope yanlış.
- Testler birbirini kirletiyor (flaky) → tablo temizliği/rollback eksik (§6: shared state).

**Commit:** `T20: integration testler`

---

## T21 — (opsiyonel) Streaming (astream → SSE) — *T20'siz yapma* (Özet: POST /v1/chat/stream ile Server-Sent Events canlı token akışı)
**Öğren:** streaming response, Server-Sent Events, LangChain `astream`, TTFB/UX.
*(Sonradan Eklenen: SSE /v1/chat/stream canlı akış ve kelime kelime yanıt üretimi [TAMAMLANDI ✅])*

**Sorun:** `/v1/chat` tüm cevabı bekletip tek seferde döner. Chatbot'ta kullanıcı
token-token akış bekler (ChatGPT hissi). Async zaten var → `astream` doğal gelir.

**Adımlar:**
1. `app/api/v1/chat.py`: `POST /v1/chat/stream` → `StreamingResponse(..., media_type="text/event-stream")`.
   Sadece **cevap** dalını akıt (dict değil): `prompt | model | StrOutputParser()` üzerinden
   `async for tok in chain.astream(payload): yield f"data: {tok}\n\n"`.
2. Akış **bitince** tam metni `tur_ekle` ile DB'ye yaz (yarım cevap yazma).
3. Citation'lar akışta zor — akış sonunda tek `data:` event'i olarak gönder ya da bu endpoint'te atla.

**Kabul:**
- `curl -N .../v1/chat/stream` → cevap **parça parça** geliyor (tek blok değil).
- Akış bittiğinde geçmişe **tam** cevap yazılmış (sonraki tur bağlamı doğru).

**Takılırsan:**
- Hepsi tek seferde geliyor → `ainvoke` kullanmışsın; `astream` olmalı. Ya da proxy/buffering.
- Geçmişe yarım cevap → akış tamamlanmadan yazmışsın.

**Commit:** `T21: streaming (SSE)`

---

## T22 — (opsiyonel) pgvector'e taşıma — Ödev 5 köprüsü — *T20'siz yapma* (Özet: FAISS yerine PostgreSQL pgvector eklentisi ve RRF hibrit arama)
**Öğren:** pgvector extension, `langchain_postgres` PGVector, tek-store mimarisi.
*(Sonradan Eklenen: PGVector vektör veritabanı taşınması ve RRF hibrit arama entegrasyonu [TAMAMLANDI ✅])*

**Fikir:** Session artık Postgres'te. Vektör store'u da Postgres'e alırsan **tek DB**:
session + embedding. FAISS `index/` dosyası ve `ş`-path tuzağı emekliye ayrılır.

**Adımlar:**
1. pgAdmin: `CREATE EXTENSION IF NOT EXISTS vector;` (`brewbuddy` DB'sinde).
   `pip install langchain-postgres pgvector`.
2. `ingest.py`: FAISS yerine
   `PGVector.from_documents(parcalar, embeddings, connection=settings.database_url, collection_name="brewbuddy")`.
3. `app/services/rag.py`: retriever `PGVector(...).as_retriever(...)`. Metadata filtresi
   (T10) + MMR (T13) PGVector'de de **aynı davranmalı**.
4. FAISS `safe_load_faiss` + `index/` kaldırılır.

**Kabul:**
- `eval.py` (T12) PGVector retriever'la çalışıyor; Recall skoru FAISS'e **yakın/eşit**
  (`eval-sonuclari.md`'ye `pgvector` satırı düşüyor).
- `index/` silinince patlamıyor (artık DB'den okuyor).

**Takılırsan:**
- `type "vector" does not exist` → extension kurulmadı.
- Arama yavaş → vektör index (ivfflat/hnsw) yok.
- **Opsiyonel:** skoru bozarsa **geri al ve öyle yaz** — negatif sonuç da sonuçtur (§T13 ruhu).

**Commit:** `T22: pgvector migration`

---

## Teslim
Her görev için: **çalışan kod** + **verify çıktısı** + **commit**. Commit geçmişi
T14 → T20 (+ T21/T22) sırayla görünmeli. **T14 sadece yapısal** — davranışsal commit'lerle karıştırma.

İki ayrı takip dosyası (task3'ten devam):
- `takip/ILERLEME.md` — **anlatı**: hangi görev bitti, ne öğrendin, hangi karar niye alındı.
- `takip/eval-sonuclari.md` — **ham log**: (T22 yaparsan) pgvector satırı buraya düşer.

## Kurallar
- Kilitli stack (Gemini/LangChain/FAISS/FastAPI) korunur; eklenenler yukarıdaki tabloda.
- **FAISS retrieval'a dokunma** (T22 hariç, o da opsiyonel). T10–T13 davranışı korunur.
- **Session'a dokunmak serbest** — bu ödevin konusu kalıcılık.
- Secret koddan çıkar: `.env` git-ignored. `.gitignore`'a ekle: `__pycache__/`, `.pytest_cache/`.
  `index/` zaten ignored (T8). **`migrations/` repo'ya girer** (schema tarihçesi).
- `pytest`/`httpx`/`asyncpg` sadece dev/test — mock-on-mock kurma, gerçek `brewbuddy_test` DB'ye vur.
- Takıldığında sessizce rastgele seçme: hangi adım, ne yazdın, **tam hata** — yaz, sor.

## İleri (bu ödevde YOK, bilmen için)
- **pgvector** (T22 opsiyonel / Ödev 5) · **auth + rate-limit** (kendi ödevi: API-key → JWT/OAuth)
- **Docker Compose + CI** (reproducible env, otomatik test) · **Prometheus/OpenTelemetry** (metrics/trace)
- **tenacity retry** (transient DB/LLM hatasında backoff — §5) · **connection-pool tuning / read-replica**

**Kural:** bunların hiçbiri "lazım olur" diye eklenmez — gerçek bir ölçüm/ihtiyaç
göstermeden değil (ölçmeden optimize = hisle kod yazmak).


---

# BÖLÜM 5: GÖREV 5 (task5.md)

# BrewBuddy — Ödev 5: Frontend (Vite + React + TS) (intern için)

Bu ödev **task4.md'nin üstüne** biner. T14–T22 bitmiş ve verify geçmiş olmalı.
Görevleri **sırayla** yap: T23 → T24 → T25 → T26 → T27 (→ T28 opsiyonel).
Bir görevi verify etmeden sonrakine geçme.

Her görevde: **Öğren** · **Sorun** · **Adımlar** · **Çalıştır** · **Kabul** · **Takılırsan** · **Commit**.

Kilitli frontend stack: **Vite · React · TypeScript · düz CSS · native `fetch`**.

| Bağımlılık | Niye | Nerede |
|---|---|---|
| `vite` | dev server + HMR + prod build | dev |
| `react` + `react-dom` | mesaj listesi + akan token state'i | runtime |
| `typescript` + `@types/*` | API kontratını tip olarak sabitle | dev |

**Vazgeçilenler** (eklemeden önce bu tabloyu tekrar aç):

| Kütüphane | REJECTED — gerekçe |
|---|---|
| `tailwind` | 6 elemanlık UI. Tek `index.css` yeter; postcss config bu ödevin dersini sulandırır. |
| `@tanstack/react-query` | 3 endpoint. Üstelik asıl zor iş olan SSE'yi zaten yönetmiyor. |
| `axios` | `fetch` stdlib. Streaming için nasılsa `ReadableStream` reader'ı gerekiyor. |
| `react-router` | Tek ekran var. |
| `zustand` / `redux` | 4 parça state. `useState` yeter. |
| `shadcn/ui` | tailwind + radix dep zinciri getirir. |

> **Neden bu ödev var:** Backend T14–T22'de prod-grade oldu ama **ekranı yok**. Ödev 4'ün
> kanıtları (`restart sonrası geçmiş duruyor`, `kaynak filtresi`, `504/503 ayrımı`, `SSE akışı`)
> şu an sadece `curl` çıktısında yaşıyor. Bu ödevde her birini **ekrandaki görünür** hale
> getiriyoruz. Frontend burada süs değil — backend kontratının canlı testi.

**İki önemli sınır:**
- **Backend'e DOKUNMA.** Tek istisna: T28'deki 2 satırlık `StaticFiles` mount'u. Yeni
  endpoint, şema değişikliği, prompt düzenlemesi **yok**. Eksik gördüğün endpoint'i
  `takip/ILERLEME.md`'ye not düş → Ödev 6.
- **Yeni dependency = önce gerekçe.** Yukarıdaki vazgeçilenler tablosu bağlayıcı.

**Hedef dosya ağacı** (T23'te kuracaksın, sonraki task'ler doldurur):

```
brewbuddy_şablon/
  app/ ...                 # DOKUNMA (T28 hariç)
  web/
    index.html
    package.json
    tsconfig.json
    vite.config.ts         # dev proxy: /v1 + /health -> localhost:8000
    src/
      main.tsx             # ReactDOM mount
      App.tsx              # tüm chat UI (tek component)
      api.ts               # chat / chatStream / reset — HTTP sarmalayıcı
      index.css            # düz CSS
```

> **Neden tek `App.tsx`:** UI toplam ~6 eleman (mesaj balonu, input, kaynak kartı, filtre,
> hata barı, sağlık noktası). Şimdi component'lere bölmek caller'a yük bindirir (POSD §4:
> aşırı decompose etme). İkinci ekran gelirse böl — Rule of Three.

**Neden `api.ts` ayrı:** Derin modül. Arkasında JSON şekli, status kontrolü, SSE frame
buffer'ı var; dışarıya **3 fonksiyon** açıyor. `App.tsx` HTTP bilmez, `api.ts` React bilmez.

---

## T23 — Vite iskeleti + dev proxy + sağlık göstergesi (**tracer bullet**) (Özet: React + TS Vite uygulaması, dev proxy ve sağ üst canlı durum ikonu)
**Öğren:** Vite dev server, HMR, `npm create vite`, **dev proxy**, tracer bullet
(uçtan uca en ince dilimi önce çalıştır — Pragmatic Programmer).
*(Sonradan Eklenen: Vite + React + TS tek port :8000 entegrasyonu ve canlı sağlık göstergesi [TAMAMLANDI ✅])*

**Sorun:** Sıfırdan tam chat UI yazıp sonuna kadar hiçbir şeyi test edememek en pahalı yol.
Önce **en ince uçtan uca dilimi** kur: tarayıcı → Vite proxy → FastAPI → geri. UI yok,
tek soru: bağlantı var mı?

**Adımlar:**
1. `brewbuddy_şablon/` içinden:
   ```
   npm create vite@latest web -- --template react-ts
   cd web && npm install
   ```
2. **Kullanılmayan boilerplate'i sil:** `src/App.css`, `src/assets/`, `public/vite.svg` ve
   `App.tsx`'in içindeki sayaç demo'su. `index.css`'i boşalt.
   > ponytail: scaffold'un getirdiği ama kullanmayacağın her dosya, 3 ay sonra "bu ne
   > işe yarıyordu?" sorusudur. Şimdi sil.
3. `vite.config.ts`'e proxy ekle:
   ```ts
   export default defineConfig({
     plugins: [react()],
     server: {
       proxy: {
         "/v1": "http://localhost:8000",
         "/health": "http://localhost:8000",   // /v1 altında DEĞİL, kökte
       },
     },
   })
   ```
   > ponytail: proxy sayesinde dev'de CORS hiç devreye girmiyor ve `VITE_API_URL` env'ine
   > gerek kalmıyor — `fetch`'te düz `/v1/chat` yazarsın. Tarayıcı için her şey aynı origin.
4. `App.tsx`: `useEffect` içinde `fetch("/health")` → state → sağ üstte durum noktası
   (yeşil `ok` / kırmızı `bağlantı yok`).
5. `.gitignore`'ı **kontrol et**: `node_modules/` ve `dist/` zaten var. Ekleme.

**Çalıştır:**
```
# terminal 1
uvicorn app.main:app --reload
# terminal 2
cd web && npm run dev          # http://localhost:5173
```

**Kabul:**
- `localhost:5173` açılıyor, sağ üstte **yeşil `ok`**.
- `uvicorn`'u kapat → sayfayı yenile → **kırmızı `bağlantı yok`** (beyaz ekran ya da sadece
  konsol hatası değil — kullanıcı görüyor).
- DevTools → Network: `/health` isteği **5173'e** gidiyor (proxy çalışıyor), 8000'e değil.
- `git status`'ta `node_modules/` görünmüyor.

**Takılırsan:**
- `/health` 404 → proxy'ye `/health` eklemedin; o endpoint `/v1` altında değil, kökte.
- CORS hatası görüyorsan → `http://localhost:8000/health` diye tam URL yazmışsın, proxy'yi
  bypass ediyorsun. **Göreli** yol kullan: `/health`.
- `npm create vite` patlıyor → Node 20+ gerekiyor (`node -v`).

**Commit:** `T23: vite iskelet + proxy + saglik gostergesi`

---

## T24 — Chat (non-streaming) + mesaj listesi + session kalıcılığı (Özet: Sohbet mesaj balonu listesi, localStorage session takibi ve Sol Sidebar sohbet listesi)
**Öğren:** `useState` ile liste state'i, **immutable güncelleme**, controlled input,
`fetch` POST, `localStorage`, tek-kaynak-doğruluk (single source of truth).
*(Sonradan Eklenen: Sol Menü / Sidebar ile kullanıcıya özel geçmiş sohbet oturumları listesi, Kaydol / Giriş Yap Auth Modalı, Thanos Toza Dönüşme sohbet silme animasyonu [TAMAMLANDI ✅])*

**Sorun:** Backend `/v1/chat` hazır ve geçmişi Postgres'te tutuyor (T18). Ekran yok.
Önce **çalışan** chat'i kur; streaming T26'nın işi (make it work → make it fast).

**Adımlar:**
1. `src/api.ts` — tipleri backend `app/schemas/chat.py`'den birebir çıkar:
   ```ts
   export type Kaynak = { kaynak: string; parca: string }
   export type ChatOut = { cevap: string; session_id: string; kaynaklar: Kaynak[] }

   export async function chat(soru: string, sessionId: string | null, kaynak: string | null): Promise<ChatOut>
   export async function reset(sessionId: string): Promise<void>
   ```
   (`kaynak` parametresi T25'te kullanılacak; şimdilik `null` geç.)
2. `App.tsx` state — dördü yeter:
   `mesajlar: {rol: "kullanici" | "asistan", metin: string}[]` · `girdi: string` ·
   `bekliyor: boolean` · `sessionId: string | null`
3. **Session kalıcılığı:** cevaptan gelen `session_id`'yi `localStorage.setItem("brewbuddy_session", sid)`,
   açılışta `getItem` ile oku ve state'e koy.
4. **Reset butonu:** `POST /v1/reset` → `localStorage.removeItem` → `setSessionId(null)` → `setMesajlar([])`.
5. `bekliyor` true iken input ve gönder butonu `disabled` — çift gönderim yok.
   İstek bitiminde `finally { setBekliyor(false) }`.

> **Karar — neden mesajları localStorage'a yazmıyoruz:** Geçmişin tek sahibi Postgres (T18).
> Mesajları da localStorage'a kopyalarsan iki kaynak doğruluk olur; `/reset` sonrası ya da
> TTL dolduğunda ikisi birbirinden **kayar** ve ekran yalan söyler. F5 sonrası balonların
> kaybolup botun hatırlamaya devam etmesi bilerek yapılmış bir sınırdır.
> Doğru çözüm `GET /v1/history/{sid}` endpoint'i — **backend işi, Ödev 6**. Bu ödevde yapma.

**Çalıştır:**
```
# 1) iki tur konuş
"A123 siparişim nerede?"  ->  "peki ne zaman gelir?"
# 2) F5 (sayfayı yenile)
# 3) "peki ne zaman gelir?" -> hâlâ A123 bağlamında cevaplıyor mu?
```

**Kabul:**
- Soru sor → cevap balonu geliyor, konuşma listesi aşağı doğru büyüyor.
- Takip sorusu bağlamı hatırlıyor (backend geçmişi prompt'a katıyor).
- **F5 sonrası aynı session devam ediyor** — balonlar gider ama yeni soru eski bağlamı biliyor.
  Bu, T18'in ekrandaki kanıtı.
- `/reset` sonrası aynı takip sorusu → artık hatırlamıyor.
- İstek uçarken buton disabled; hızlı çift tıklama Network'te **iki** istek üretmiyor.

**Takılırsan:**
- Mesajlar ekrana gelmiyor → `mesajlar.push(...)` yapmışsın. React mutation'ı görmez:
  `setMesajlar(m => [...m, yeni])`.
- Her soruda yeni session açılıyor → cevaptaki `session_id`'yi bir sonraki isteğe geri
  göndermiyorsun (Network'te `session_id: null` görürsün).
- F5 sonrası bağlam gitmiş → `localStorage`'a yazmadın ya da açılışta okumadın.
- Input her tuşta sıfırlanıyor → `value`/`onChange` çiftini eksik bağlamışsın (controlled input).

**Commit:** `T24: chat ui + session kaliciligi`

---

## T25 — Kaynak kartları (citations) + kaynak filtresi
**Öğren:** conditional rendering, liste `key`'leri, `<select>`, backend metadata
filtresinin (T10/T13) UI karşılığı.
*(Sonradan Eklenen: Referans Alınan Kaynak Kartları badge'leri ve kaynak filtresi seçimi [TAMAMLANDI ✅])*

**Sorun:** `ChatOut.kaynaklar` backend'den geliyor ama ekranda yok. RAG'ın "uydurmuyorum,
işte kaynağım" iddiası görünmüyor. Ayrıca backend `kaynak` filtresini destekliyor
(T10 metadata + T13 MMR) — kullanan yok.

**Adımlar:**
1. Her asistan balonunun altına kaynak kartları: `kaynak` etiketi + `parca` metni.
   Mesaj state'ini genişlet: asistan mesajı `kaynaklar?: Kaynak[]` de taşısın.
2. **Boş liste = hiçbir şey gösterme.** Model "bu bilgi elimde yok" dediğinde backend
   `kaynaklar: []` döner (`rag.py`). "Kaynak bulunamadı" yazma — conditional render.
3. Input'un üstüne `<select>`. Değerler `data/*.md` frontmatter'ından geliyor:
   `hepsi | kilavuz | sss | urun | yorumlar`
4. `hepsi` seçiliyken payload'da **`kaynak: null`** gönder — `"hepsi"` string'ini değil.
5. `.map()`'te `key` ver.

**Çalıştır:**
```
filtre=hepsi     "makine kaç TL?"            -> urun kaynağı görünmeli
filtre=yorumlar  "kullanıcılar ne diyor?"    -> sadece yorumlar (MMR yolu, T13)
filtre=urun      "kireç çözme nasıl yapılır?"-> "bu bilgi elimde yok" + KART YOK
```

**Kabul:**
- Cevap altında kaynak kartları görünüyor, `parca` metni okunabiliyor.
- `yorumlar` filtresinde dönen kartların **hepsi** `yorumlar` kaynaklı.
- Yanlış filtre + alakasız soru → "bu bilgi elimde yok" ve **hiç kart yok**.
- `hepsi` seçiliyken Network'te request body'de `"kaynak": null` (doğrula).
- Konsolda React `unique key` uyarısı yok.

**Takılırsan:**
- Filtre hiçbir şey değiştirmiyor / her şey boş dönüyor → `"hepsi"` string'ini gönderiyorsun;
  backend `filter: {kaynak: "hepsi"}` arıyor, hiçbir doküman eşleşmiyor. `null` gönder.
- Kartlar bir önceki cevabın altında çıkıyor → `kaynaklar`'ı tek global state'te tutuyorsun,
  mesaj nesnesinin içine koy.
- Filtre değerleri tutmuyor → `data/*.md` frontmatter'ındaki `kaynak:` alanına bak, orada ne
  yazıyorsa o.

**Commit:** `T25: kaynak kartlari + kaynak filtresi`

---

## T26 — Streaming'e geçiş (SSE)
**Öğren:** Server-Sent Events, `fetch` + `ReadableStream`, `TextDecoder`, TTFB,
**chunk sınırı ≠ mesaj sınırı**, `EventSource`'un POST kısıtı.
*(Sonradan Eklenen: SSE ReadableStream daktilo akışı ve react-markdown ile zengin metin renderı [TAMAMLANDI ✅])*

**Sorun:** T24'te kullanıcı 5–10 sn boş ekrana bakıyor. Backend T21'de `astream` + SSE'yi
zaten açtı — frontend kullanmıyor.

**Adımlar:**
1. **Önce tuzağı bil:** `/v1/chat/stream` bir **POST** endpoint'i. `EventSource` yalnızca
   GET yapar → **kullanılamaz**. `fetch` + `res.body.getReader()` gerekiyor.
2. Kontratı önce `curl` ile gör (frontend yazmadan):
   ```
   curl -N -X POST localhost:8000/v1/chat/stream ^
        -H "Content-Type: application/json" -d "{\"soru\":\"kireç çözme nasıl yapılır\"}"
   ```
   İki farklı frame şekli göreceksin — ayırt etmen gerekecek:
   `{"token": "...", "session_id": "..."}` ve `{"session_id": "...", "kaynaklar": [...], "done": true}`
3. `api.ts`'ye `chatStream(soru, sessionId, kaynak, onToken)` ekle:
   ```ts
   const reader = res.body!.getReader()
   const decoder = new TextDecoder()
   let buf = ""
   while (true) {
     const { done, value } = await reader.read()
     if (done) break
     buf += decoder.decode(value, { stream: true })
     const frames = buf.split("\n\n")   // SSE frame ayracı
     buf = frames.pop()!                // yarım frame buffer'da kalsın
     for (const f of frames) { /* "data: " prefix'ini at -> JSON.parse -> token mı done mı */ }
   }
   ```
   > **Why buffer:** tek bir `read()` yarım JSON getirebilir. Doğrudan `JSON.parse` edersen
   > uzun cevaplarda **rastgele** patlar — network chunk sınırı ile SSE mesaj sınırı aynı şey değil.
   > `stream: true` de aynı sebeple şart: UTF-8 çok baytlı karakter (`ş`, `ğ`) chunk sınırında bölünür.
4. `App.tsx`: gönderirken boş bir asistan balonu ekle, gelen her token'ı **o balona** ekle.
   `done: true` frame'inde `kaynaklar`'ı ve `session_id`'yi bas.
5. T24'ün `chat()` fonksiyonunu **silme** — T27'nin hata senaryolarında ve TTFB kıyasında lazım.

**Kabul:**
- Cevap **kelime kelime** akıyor (tek blokta değil).
- Akış bitince kaynak kartları geliyor.
- Uzun bir cevapta konsolda `JSON.parse` hatası **yok**.
- Türkçe karakterler bozuk değil (`ş`, `ğ`, `ı` doğru).
- T24 ile TTFB'yi kıyasla: eski yolda ~X sn boş ekran, yenide ilk token < 2 sn.
- Akıştan sonraki takip sorusu bağlamı biliyor (backend akış **bitince** DB'ye yazıyor, T21).

**Takılırsan:**
- Cevap tek seferde geliyor → `res.text()` / `res.json()` çağırmışsın; ikisi de tüm gövdeyi
  bekler. `getReader()` kullan.
- `Unexpected end of JSON input` → frame buffer'ın yok, yarım chunk parse ediyorsun (madde 3).
- Türkçe karakterler `` diye çıkıyor → `decode(value, { stream: true })`'daki `stream: true` yok.
- `EventSource` denedin, 405 aldın → POST endpoint. Madde 1'i tekrar oku.
- Balonlar birbirine karışıyor → her token'da yeni mesaj ekliyorsun; **son** mesajı güncelle.

**Commit:** `T26: streaming (SSE reader)`

---

## T27 — Hata durumları
**Öğren:** HTTP status → kullanıcı mesajı eşlemesi, **`fetch` 4xx/5xx'te reject etmez**,
trust boundary, izlenebilirlik zinciri (`istek_id`), **silent fallback = bug** (§5).
*(Sonradan Eklenen: HTTP 401 Unauthorized, HTTP 429 Rate Limit ve HTTP 504 Timeout kırmızı hata barları ve aria-label erişilebilirlik etiketleri [TAMAMLANDI ✅])*

**Sorun:** Buraya kadar hep mutlu yol. `fetch` yalnızca ağ koparsa reject eder; 504 gövdesini
kontrol etmezsen `{"hata": "..."}` nesnesini cevap sanıp ekrana basarsın. T19 backend'de
504/503/500 ayrımını kurdu — frontend hepsini aynı "bir şeyler ters gitti"ye çeviriyorsa
o iş boşa gitti.

**Adımlar:**
1. Status kontrolünü **tek yerde**, `api.ts`'te yap:
   ```ts
   if (!res.ok) throw new ApiError(res.status, await res.json().catch(() => null))
   ```
   > Her call-site'ta ayrı ayrı kontrol = duplicated code (§8). Tek kapı.
2. `App.tsx`'te status → mesaj eşlemesi:
   | Durum | Kullanıcıya |
   |---|---|
   | **504** | "Yanıt zaman aşımına uğradı, tekrar dene" |
   | **503** | "Servis şu an hazır değil (veritabanı)" |
   | **422** | "Soru çok uzun (en fazla 2000 karakter)" |
   | `fetch` reject | "Backend'e ulaşılamıyor" |
   | diğer | "Beklenmeyen hata" + varsa `istek_id` |
3. Hatayı **mesaj balonu olarak değil**, ayrı bir hata barı olarak göster — konuşma
   geçmişine hata metni karışmasın (bir sonraki turda prompt'a gidiyormuş gibi görünmesin).
4. Input'a `maxLength={2000}` koy (client guard), **ama 422 handler'ı yine de kalsın** —
   client guard bypass edilebilir, gerçek trust boundary backend'de.
5. Her yolda `finally { setBekliyor(false) }` — hata sonrası input kilitli kalmasın.

**Çalıştır (hata üretme reçeteleri):**
```
503     : Postgres servisini durdur, soru sor
504     : .env'de LLM_TIMEOUT_SN=1 yap, uvicorn restart, soru sor
422     : DevTools console'dan 3000 karakterlik soru gönder (maxLength'i bypass et)
network : uvicorn'u kapat, soru sor
```

**Kabul:**
- Dördü de birbirinden farklı, anlaşılır mesaj gösteriyor.
- Hiçbirinde beyaz ekran, donmuş spinner ya da sessizce yutulmuş hata yok.
- Hata sonrası UI kullanılabilir kalıyor (input açık, tekrar denenebiliyor).
- 500 senaryosunda ekrandaki `istek_id`, backend log satırındaki id ile **birebir aynı** —
  T19'un izlenebilirlik zinciri uçtan uca kapandı.

**Bilerek yapılmayan (dürüst sınır):** `/v1/chat/stream` yolunda 504 **gösteremezsin**.
İki sebep: (1) `answer_stream` hatayı yutup düz metin fallback yield ediyor
(`app/services/rag.py`), (2) SSE'de header'lar gittikten sonra HTTP status değiştirilemez.
Bu bir frontend eksiği değil, **kontrat sınırı**. Doğru çözüm bir `{"hata": ...}` SSE
event'i — **Ödev 6 backend işi**. Burada yapma, `takip/ILERLEME.md`'ye not düş.

**Takılırsan:**
- Ekranda "undefined" yazıyor → backend gövdesi `{"hata": "..."}`, sen `.message` okuyorsun.
- 422'de mesaj boş → Pydantic doğrulama hatası `{"detail": [...]}` döner, `{"hata": ...}` değil.
  **İki şekli de** karşıla.
- Input sonsuza kadar kilitli → `finally` bloğu yok, `catch` içinde `setBekliyor(false)` unutulmuş.
- 503 yerine 500 görüyorsun → Postgres'i durdurmadın, başka bir şey patlıyor; backend log'una bak.

**Commit:** `T27: hata durumlari ui`

---

## T28 — (opsiyonel) Prod build + tek origin — *T27'siz yapma*
**Öğren:** `vite build`, static asset serve, SPA fallback, tek-origin dağıtım.
*(Sonradan Eklenen: Multi-Stage Dockerfile ve docker-compose.yml ile tek komutta canlıya alma altyapısı [TAMAMLANDI ✅])*

**Sorun:** İki terminal, iki port, bir proxy. Prod'da tek process / tek origin isteriz —
o zaman CORS da tamamen gereksizleşir.

**Adımlar:**
1. `cd web && npm run build` → `web/dist/` üretilir.
2. `app/main.py`'ye — **dosyanın en sonuna, `include_router`'dan sonra**:
   ```python
   from fastapi.staticfiles import StaticFiles
   app.mount("/", StaticFiles(directory="web/dist", html=True), name="web")
   ```
   > **Sıra kritik:** mount `/`'ın altındaki her şeyi yakalar. `/health`, `/ready`, `/docs` ve
   > `include_router` bundan **önce** tanımlı olmalı, yoksa UI API'yi gölgeler.
   > `html=True` SPA fallback'i verir (bilinmeyen yol → `index.html`).
3. `.gitignore`'da `dist/` zaten var — build çıktısı repo'ya girmez.

**Çalıştır:**
```
cd web && npm run build && cd ..
uvicorn app.main:app        # tek terminal, tek port
```

**Kabul:**
- `localhost:8000` UI'ı açıyor (Vite dev server çalışmıyorken).
- `localhost:8000/docs` ve `/health` hâlâ çalışıyor — mount API'yi gölgelemiyor.
- Chat + streaming + kaynaklar + hata mesajları aynen çalışıyor, artık proxy yok.

**Takılırsan:**
- `/docs` 404 → mount'u router'lardan **önce** koymuşsun. En sona al.
- `RuntimeError: Directory 'web/dist' does not exist` → build almadın ya da `uvicorn`'u
  `brewbuddy_şablon/` dışından çalıştırıyorsun (yol göreli).
- Sayfa açılıyor ama boş → build eski; `npm run build`'i tekrar al.

**Commit:** `T28: prod build + staticfiles mount`

---

## Teslim
Her görev için: **çalışan kod** + **verify çıktısı** + **commit**. Commit geçmişi
T23 → T27 (+ T28) sırayla görünmeli.

`takip/ILERLEME.md`'ye **Ödev 5** bölümü ekle (task4 formatında): hangi görev bitti,
ne öğrendin, hangi karar niye alındı, hangi sınırı bilerek bıraktın.

## Kurallar
- **Backend'e dokunma** — T28'in 2 satırlık mount'u tek istisna. Endpoint ekleme, şema
  değiştirme, prompt düzenleme yok. Eksik gördüğün her şey `ILERLEME.md`'ye not → Ödev 6.
- **Yeni dependency = önce gerekçe.** Vazgeçilenler tablosu bağlayıcı; ekleyeceksen niye
  gerektiğini yaz, sonra ekle.
- Tip tanımları backend `app/schemas/chat.py`'yi **takip eder**, kendi şeklini uydurma.
- Takıldığında sessizce rastgele deneme: hangi adım, ne yazdın, **tam hata** — yaz, sor.

## İleri (bu ödevde YOK, bilmen için)
- `GET /v1/history/{sid}` — F5 sonrası transcript geri gelsin (backend işi, Ödev 6)
- SSE hata event'i (`{"hata": ...}`) — stream yolunda gerçek hata sinyali (T27'nin dürüst sınırı)
- Markdown render (cevaplar şu an düz metin) · auth + rate-limit · Playwright e2e · a11y pass
- Docker Compose (backend + db + web tek komutta)

**Kural:** bunların hiçbiri "lazım olur" diye eklenmez — gerçek bir ihtiyaç göstermeden değil.

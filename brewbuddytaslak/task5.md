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

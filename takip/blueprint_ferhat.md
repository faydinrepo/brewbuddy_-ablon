# FitBuddy — MVP Mimari Blueprint

> **Ürün tek cümlede:** Kullanıcının profilinden **kanıta dayalı haftalık antrenman programı + günlük beslenme planı** üreten, kullanıcı logladıkça **haftalık revize eden** mobil agentic-RAG asistanı.

Bu doküman bir **yapım planıdır**. Her karar çizilerek anlatılmıştır.

---

## İÇİNDEKİLER

```
 §1   Scope sınırı                     §5.8 ⭐ Deterministik UI desteği
 §2   Stack katman keki                §6   RAG mimarisi
 §2.2 ⭐ Model seçimi (GPT-5.4 nano)   §7   Veritabanı mimarisi
 §2.3 ⭐ Cache stratejisi              §8   API yüzeyi + SSE
 §3   ⭐ Mimari: Katmanlı 101 + ağaç    §9   Mobil mimari
 §4   Veri yerleşim kararı (3 katman)  §10  Dağıtım topolojisi + degradasyon
 §5   LangGraph mimarisi               §11  Klasör yapısı (tüm repo)
                                       §12  Yapım sırası · §13 Kapsam dışı · §14 Risk

 📎 Yan doküman: expo_manual.md (mobil kurulum · routing · SSE tuzakları)
                 blueprint_analiz.md (eski blueprint denetimi)
```

---

## §1 — SCOPE SINIRI

```
╔══════════════════════════════════════════════════════════════════════╗
║                          ✅ MVP İÇİNDE                                ║
╠══════════════════════════════════════════════════════════════════════╣
║  1. Onboarding & profil (ilaç/hastalık beyanı dahil)                 ║
║  2. Program üretimi     → haftalık split + günlük makro + öğün       ║
║  3. Log                 → antrenman setleri + doğal dil öğün         ║
║  4. Haftalık revizyon   → log → ölçüm → yeni program                 ║
║  5. Kanıtlı soru-cevap  → künye + kanıt gücü rozeti                  ║
║  6. Deterministik guardrail kapıları                                 ║
╚══════════════════════════════════════════════════════════════════════╝
╔══════════════════════════════════════════════════════════════════════╗
║                          ❌ MVP DIŞINDA                               ║
╠══════════════════════════════════════════════════════════════════════╣
║  kas haritası · rehabilitasyon motoru · takviye katalogu             ║
║  ilaç etkileşim motoru · 3D animasyon · postür analizi               ║
║  sesli koçluk · ayrı "empatik sohbet" modülü                         ║
╚══════════════════════════════════════════════════════════════════════╝
                      gerekçeler → §13
```

**MVP'nin bittiği yer:** kullanıcı kayıt olur → profil verir → program alır → bir hafta uygular ve loglar → hafta sonunda revize program alır. Nokta.

---

## §2 — STACK KATMAN KEKİ

```
┌──────────────────────────────────────────────────────────────────────┐
│ 📱 KATMAN 1 — MOBİL          Expo SDK + Expo Router · TypeScript     │
│                                                                      │
│    ┌──────────┬───────────┬────────────┬────────────┐                │
│    │ 💬 Sohbet │ 🏋️ Program │ 🍽️ Beslenme │ 📈 İlerleme │                │
│    └──────────┴───────────┴────────────┴────────────┘                │
│    TanStack Query (cache · retry)   react-native-sse (stream)        │
└───────────────────────────────┬──────────────────────────────────────┘
                                │  HTTPS · JWT · SSE
┌───────────────────────────────▼──────────────────────────────────────┐
│ 🌐 KATMAN 2 — API             FastAPI (async, Python 3.12)           │
│                                                                      │
│    auth(JWT) → rate limit(slowapi) → pydantic doğrulama → SSE encoder│
│    ⚠️ İş mantığı YOK. Sadece taşır ve doğrular.                      │
└───────────────────────────────┬──────────────────────────────────────┘
                                │  FitState
┌───────────────────────────────▼──────────────────────────────────────┐
│ 🤖 KATMAN 3 — AGENT           LangGraph                              │
│                                                                      │
│    profil_yukle → router → [uzman düğüm] → ╔guardrail╗ → çıkış       │
│    checkpointer: PostgresSaver (çok turlu onboarding)                │
└───────────────────────────────┬──────────────────────────────────────┘
                                │  tool call (LLM function calling)
┌───────────────────────────────▼──────────────────────────────────────┐
│ 🔧 KATMAN 4 — TOOL / DOMAIN                                          │
│                                                                      │
│  ┌──────────────┬──────────────┬───────────────┬─────────────────┐  │
│  │ hesap.py     │ guardrail.py │ repo.py       │ retriever.py    │  │
│  │ 🐍 saf math  │ 🐍 saf kural │ 📊 SQL        │ 🔍 RRF + çarpan │  │
│  │ 0 bağımlılık │ 0 bağımlılık │               │  ↑ TTLCache     │  │
│  └──────────────┴──────────────┴───────────────┴─────────────────┘  │
│           ⚡ §5.8 hızlı yol bu katmana DOĞRUDAN girer —              │
│              Katman 3'ü (LLM) tamamen atlar                          │
└───────────────────────────────┬──────────────────────────────────────┘
                                │  SQL · vector
┌───────────────────────────────▼──────────────────────────────────────┐
│ 🗄️ KATMAN 5 — VERİ            PostgreSQL 16 + pgvector + pg_trgm     │
│                                                                      │
│  referans(besin,egzersiz) · kullanıcı(profil,program,log)            │
│  kanıt(kanit_chunk) · langgraph_checkpoint                           │
└──────────────────────────────────────────────────────────────────────┘

        ▲ dışarı çıkan TEK şey ▼
   ┌──────────────────────────────────────┐
   │ 🌍 LLM API — GPT-5.4 nano             │
   │    + embedding (aynı sağlayıcı)       │
   │    Sağlık verisi gönderilmez —        │
   │    profil anonim sayıya indirgenir.   │
   └──────────────────────────────────────┘
```

### 2.1 Seçim gerekçeleri

```
 KATMAN      │ SEÇİM              │ NEDEN                        │ MALİYET
─────────────┼────────────────────┼──────────────────────────────┼──────────
 Mobil       │ Expo + RN          │ tek kod iOS/Android/web      │ 0 · OSS
 Stream      │ react-native-sse   │ RN'de EventSource yok        │ 0 · OSS
 Backend     │ FastAPI            │ LangGraph ile aynı dil       │ 0 · OSS
 DB          │ Postgres+pgvector  │ tek motor: ilişkisel+vektör  │ 0 · OSS
 Cache       │ in-memory TTLCache │ tek worker'da yeter (§2.3)   │ 0 · stdlib
 Orkestrasyon│ LangGraph          │ zorunlu guardrail geçidi     │ 0 · OSS
 LLM         │ GPT-5.4 nano       │ en ucuz + en iyi agentic     │ $0.18/1M
 Embedding   │ aynı sağlayıcı,    │ tek SDK, tek anahtar         │ ~$0.02/1M
             │ küçük model, 768d  │                              │
```

### 2.2 Model seçimi — neden GPT-5.4 nano

> **Karar kriteri:** free tier değil, **agentic tool-calling'i gerçekten yapabilen en ucuz model.** 8 turluk ReAct döngüsünde model yanlış tool seçerse maliyet zaten katlanıyor — ucuz ama beceriksiz model pahalıdır.

```
 ÖLÇÜT                  │ GPT-5.4 nano │ Gemini 3.1 Flash-Lite │ KAZANAN
────────────────────────┼──────────────┼───────────────────────┼──────────
 Blended fiyat /1M      │  $0.18       │  $0.22                │ 🏆 nano
 Cached input /1M       │  $0.02       │  $0.025               │ 🏆 nano
 Intelligence Index     │  38          │  25                   │ 🏆 nano
 Genel skor tahmini     │  65.99       │  50.15                │ 🏆 nano
 ⭐ Agentic/tool use ort.│  42.9        │  (ölçülmemiş)         │ 🏆 nano
 ⭐ Reasoning            │  ✅ var      │  ❌ yok               │ 🏆 nano
 Çıktı hızı             │  168 tok/s   │  308 tok/s            │    gemini
 Context penceresi      │  400k        │  1M                   │    gemini
 Multimodal             │  66.1%       │  73.2%                │    gemini
 TTFT                   │  4.36 s      │  5.79 s               │ 🏆 nano
```

**Gemini'nin kazandığı 3 şey FitBuddy'de işe yaramıyor:**

```
 ┌──────────────┬──────────────────────────────────────────────────┐
 │ 1M context   │ En büyük prompt'umuz ~30k token. 400k zaten 13× │
 │              │ fazla. Ödemediğimiz kapasite.                    │
 ├──────────────┼──────────────────────────────────────────────────┤
 │ 308 tok/s    │ SSE ile kelime kelime akıyor; 168 tok/s okuma    │
 │              │ hızının çok üstünde. Kullanıcı farkı görmez.     │
 ├──────────────┼──────────────────────────────────────────────────┤
 │ Multimodal   │ MVP'de görsel girdi yok. (Yemek fotoğrafı        │
 │              │ özelliği gelirse bu satır yeniden değerlendirilir)│
 └──────────────┴──────────────────────────────────────────────────┘
```

**Reasoning'in olmaması neden risk:** `program_uret` düğümü 8 tura kadar tool zinciri kuruyor — "önce makro hesapla, sonra o makroya göre öğün ara, sonra hacim kanıtına bak, sonra ekipmana göre hareket seç". Reasoning'siz model bu zinciri sık sık yanlış sırada kurar; her yanlış tur ekstra ücret + yanlış program demektir.

**Kaba maliyet tahmini** (1000 aktif kullanıcı/ay):

```
 İŞLEM                │ ~TOKEN │ BİRİM   │ AY/KULLANICI │ 1000 KULL.
──────────────────────┼────────┼─────────┼──────────────┼───────────
 program üretimi      │  ~29k  │ $0.005  │ ×1           │  $5
 soru-cevap           │   ~6k  │ $0.001  │ ×20          │ $20
 haftalık revizyon    │  ~22k  │ $0.004  │ ×4           │ $16
 router (niyet)       │  ~0.5k │ ~$0.0001│ ×25          │  $2.5
──────────────────────┴────────┴─────────┴──────────────┼───────────
                                          TOPLAM ≈      │ ~$44/ay
                              prompt cache ile (~%40 ↓) │ ~$27/ay
```

> Rakamlar kaba tahmindir; Faz 4'te gerçek token telemetrisiyle güncellenir. Amaç mertebeyi görmek: **kullanıcı başına ayda ~4 kuruş.**

**Geçiş kolaylığı:** Model bağımlılığı tek dosyada (`app/agent/llm.py`) izole. Sağlayıcı değişimi tool sözleşmelerini etkilemez — `araclar.py` LangChain `@tool` dekoratörüyle sağlayıcıdan bağımsız.

### 2.3 Cache stratejisi — Redis mi, Memcached mi, düz memory mi?

```
                  ┌──────────────────────────────┐
                  │ Kaç uvicorn worker/instance? │
                  └────────┬─────────────┬───────┘
                          1              >1
                           │              │
                           ▼              ▼
              ╔═══════════════════╗  ╔═══════════════╗
              ║ 🐍 in-memory      ║  ║ 🔴 Redis      ║
              ║   TTLCache        ║  ║   (docker'da  ║
              ║   0 altyapı       ║  ║    tek satır) ║
              ║   ✅ MVP BURADA   ║  ║   sonra       ║
              ╚═══════════════════╝  ╚═══════════════╝

              ╔═══════════════════════════════════════╗
              ║ ⛔ Memcached — REJECTED                ║
              ║ Redis'in yapabildiğinin alt kümesi.    ║
              ║ Veri yapısı yok, persistence yok,      ║
              ║ rate-limit sayacı için atomik INCR yok.║
              ║ Redis varken tercih sebebi kalmıyor.   ║
              ╚═══════════════════════════════════════╝
```

**Ne cache'lenir, ne cache'lenmez:**

```
 KATMAN                 │ CACHE?│ NEREDE        │ TTL   │ NEDEN
────────────────────────┼───────┼───────────────┼───────┼──────────────────
 LLM prompt öneki       │  ✅   │ sağlayıcı     │ —     │ $0.18 → $0.02
 (system prompt + tool  │       │ tarafında     │       │ 9× ucuz. Ön ek
  şemaları)             │       │ (otomatik)    │       │ SABİT tutulmalı.
 Sorgu embedding'i      │  ✅   │ TTLCache      │ 1 sa  │ aynı soru → aynı
                        │       │ (1000 giriş)  │       │ vektör
 RAG retrieval sonucu   │  ✅   │ TTLCache      │ 30 dk │ SSS'lerde yüksek
 (sorgu+konu → top5)    │       │ (500 giriş)   │       │ isabet
 Referans veri          │  ❌   │ —             │ —     │ Postgres indeksli,
 (besin/egzersiz)       │       │               │       │ zaten <1ms. YAGNI
 Kullanıcı programı     │  ❌   │ —             │ —     │ mobilde TanStack
                        │       │               │       │ Query zaten tutuyor
 Rate limit sayacı      │  ⚠️   │ in-memory →   │ —     │ tek worker'da
                        │       │ Redis (>1 wkr)│       │ sorun yok
```

```python
# app/core/cache.py — MVP'nin TAMAMI bu kadar.
from cachetools import TTLCache
from hashlib import sha256

_embedding_cache = TTLCache(maxsize=1000, ttl=3600)
_retrieval_cache = TTLCache(maxsize=500,  ttl=1800)

def anahtar(*parcalar: str) -> str:
    return sha256("|".join(parcalar).encode()).hexdigest()

# ponytail: tek worker varsayımı. 2. worker eklendiği gün
# bu iki satır Redis'e taşınır — çağrı yerleri değişmez.
```

**Redis'e geçiş tetiği (tek ve net):** `uvicorn --workers` 1'den büyük olduğu an, veya 2. konteyner ayağa kalktığı an. O noktada `docker-compose.yml`'a 5 satır redis servisi + `cachetools` yerine `redis.asyncio` girer; çağrı yerleri (`anahtar()` arayüzü) aynı kalır.

**Prompt cache disiplini** — en büyük tasarruf burada:

```
 ┌────────────────────────────────────────────────────────────┐
 │ HER İSTEKTE AYNI SIRA (cache ön eki bozulmasın):           │
 │                                                            │
 │  1. system prompt      ← SABİT, asla değişmez  ┐           │
 │  2. tool şemaları      ← SABİT, düğüm başına   ├─ CACHE'Lİ │
 │  3. few-shot örnekler  ← SABİT                 ┘  $0.02/1M │
 │  ─────────────────────────────────────────────             │
 │  4. kullanıcı profili  ← değişken              ┐           │
 │  5. konuşma geçmişi    ← değişken              ├─ TAM ÜCRET│
 │  6. tool sonuçları     ← değişken              ┘  $0.18/1M │
 │                                                            │
 │ ⚠️ Değişken içeriği yukarı taşımak cache'i TAMAMEN bozar.  │
 └────────────────────────────────────────────────────────────┘
```

---

## §3 — MİMARİ: **KATMANLI (LAYERED)** — 101

> **Seçilen sistem:** 4 katmanlı mimari. Ok hep yukarıdan aşağı akar.
> Ezberlenecek **tek kural** var: `domain/` hiçbir şeyi import etmez.
>
> *(Hexagonal / ports-adapters bilerek kullanılmadı: bu proje için taşınacak yük, öğrenilecek fayda değil. Katmanlı mimari aynı korumayı tek kuralla veriyor.)*

### 3.1 Dört katman

> §2'deki "katman keki" **tüm sistemi** gösteriyordu (mobil dahil, 5 katman).
> Buradaki 4 katman **sadece backend'in içi** — yani §2'nin 2., 3. ve 4. katmanının açılımı.

```
 ┌───────────────────────────────────────────────────────────────┐
 │ 1️⃣  SUNUM KATMANI                                api/         │
 │                                                               │
 │    HTTP endpoint · JWT kontrolü · SSE · girdi doğrulama       │
 │                                                               │
 │    ⛔ İş mantığı YOK. Alır, aşağı verir, cevabı döndürür.     │
 └──────────────────────────────┬────────────────────────────────┘
                                │ çağırır
 ┌──────────────────────────────▼────────────────────────────────┐
 │ 2️⃣  AKIŞ KATMANI                               agent/         │
 │                                                               │
 │    LangGraph · hangi düğüm ne zaman · tool çağrıları          │
 │                                                               │
 │    ⛔ SQL yazmaz, kural hesaplamaz. Sadece KOORDİNE eder.     │
 └───────────┬───────────────────────────────────┬───────────────┘
             │ çağırır                           │ çağırır
 ┌───────────▼─────────────────────┐ ┌───────────▼───────────────┐
 │ 3️⃣  İŞ KATMANI       domain/    │ │ 4️⃣  VERİ KATMANI          │
 │                                 │ │                           │
 │   hesap.py                      │ │   db/repo.py  → Postgres  │
 │     TDEE · makro · hacim        │ │   rag/        → pgvector  │
 │   guardrail.py                  │ │   llm.py      → model API │
 │     K1..K7 güvenlik kuralları   │ │   cache.py    → TTLCache  │
 │   kurallar.py                   │ │                           │
 │     revizyon karar tablosu      │ │   ⛔ Kural BİLMEZ.        │
 │                                 │ │      Sadece getirir/yazar.│
 │   🔒 HİÇBİR ŞEY import ETMEZ    │ │                           │
 └─────────────────────────────────┘ └───────────────────────────┘

              ✗ Aşağıdan yukarı ok YOK.
              domain/ ne agent'ı, ne db'yi, ne api'yi tanır.
```

### 3.2 Tek kural: `domain/` saf kalır

```
 ┌──────────────────────────────────────────────────────────────┐
 │  domain/ içinde şunlar YAZILAMAZ:                            │
 │                                                              │
 │    ❌ import sqlalchemy      ❌ import httpx                 │
 │    ❌ import openai          ❌ import langgraph             │
 │    ❌ import fastapi         ❌ from app.db import ...       │
 │                                                              │
 │  İZİN VERİLEN: stdlib + pydantic. Bitti.                     │
 └──────────────────────────────────────────────────────────────┘
```

**Neden bu kural?** Bu bir sağlık uygulaması. `hesapla_makro` yanlış sayı verirse ya da `guardrail` bir kuralı atlarsa kullanıcının sağlığına dokunuyor. Bu iki dosya **veritabanı olmadan, LLM olmadan, internet olmadan, milisaniyede** test edilebilir olmak zorunda. Kural bunu garanti eder.

**CI'da otomatik denetlenir:**

```bash
# domain/ dış paket import ediyorsa build kırılır
! grep -rE "^(from|import) (sqlalchemy|httpx|openai|langgraph|fastapi)" app/domain/
```

### 3.3 Bu kod nereye gidiyor? — karar ağacı

```
                    ┌─────────────────────────┐
                    │   Yeni kod yazıyorum    │
                    └────────────┬────────────┘
                                 ▼
                 ┌───────────────────────────────┐
                 │ HTTP isteği alıp veriyor mu?  │
                 └───┬───────────────────────┬───┘
                   EVET                    HAYIR
                     │                       ▼
                     ▼            ┌──────────────────────────┐
                 📁 api/          │ Düğüm sırası / tool      │
                                  │ çağrısı düzenliyor mu?   │
                                  └──┬───────────────────┬───┘
                                   EVET               HAYIR
                                     │                  ▼
                                     ▼       ┌────────────────────────┐
                                 📁 agent/   │ Dış dünyaya mı gidiyor?│
                                             │ (DB · API · dosya)     │
                                             └──┬─────────────────┬───┘
                                              EVET             HAYIR
                                                │                │
                                                ▼                ▼
                                    📁 db/ rag/ llm.py     📁 domain/
                                                            (saf kural)
```

**Örnekler:**

```
 YAZILACAK ŞEY                          │ NEREYE
────────────────────────────────────────┼──────────────────
 "Kilo × 2.2 = protein hedefi"          │ domain/hesap.py
 "1200 kcal altı reddedilir"            │ domain/guardrail.py
 "Uyum <%70 ise hacmi %20 düşür"        │ domain/kurallar.py
 "SELECT * FROM egzersiz WHERE ..."     │ db/repo.py
 "Modele mesaj gönder, cevabı al"       │ llm.py
 "Önce makro hesapla sonra egzersiz ara"│ agent/dugumler/
 "POST /v1/sohbet SSE döndürsün"        │ api/v1/sohbet.py
```

### 3.4 Dosya ağacı — backend

```
 backend/app/
 │
 ├── main.py                    FastAPI uygulaması, router kaydı
 │
 ├── 1️⃣ api/
 │   └── v1/
 │       ├── auth.py            kayıt · giriş · JWT
 │       ├── profil.py          onboarding kaydı
 │       ├── sohbet.py          POST /v1/sohbet  (SSE)
 │       ├── log.py             antrenman + öğün kaydı
 │       └── rapor.py           haftalık rapor
 │
 ├── 2️⃣ agent/
 │   ├── graf.py                LangGraph: düğümler + kenarlar
 │   ├── durum.py               FitState
 │   ├── araclar.py             7 tool tanımı (@tool)
 │   ├── promptlar.py           system prompt (cache öneki SABİT)
 │   └── dugumler/
 │       ├── router.py          niyet sınıflandırma
 │       ├── program_uret.py    ReAct döngüsü
 │       ├── log_kaydet.py
 │       ├── soru_yanitla.py
 │       ├── revizyon.py
 │       ├── sohbet.py
 │       ├── onay.py            ⏸️ interrupt kapıları
 │       └── guardrail_dugum.py çıkış geçidi
 │
 ├── 3️⃣ domain/                 🔒 SAF — hiçbir şey import etmez
 │   ├── hesap.py               BMR · TDEE · makro · hacim · deload
 │   ├── guardrail.py           K1..K7 + disclaimer
 │   ├── kurallar.py            revizyon karar tablosu
 │   └── tipler.py              Cinsiyet · Hedef · MakroHedef
 │
 ├── 4️⃣ db/
 │   ├── models.py              SQLAlchemy tabloları
 │   ├── repo.py                sorgular (tek yazma noktası)
 │   ├── session.py             engine + oturum
 │   └── kripto.py              AES-256 kolon şifreleme
 │
 ├── 4️⃣ rag/
 │   ├── ingest.py              korpus yükleme + yankı odası kapısı
 │   └── retriever.py           RRF + çarpanlar
 │
 ├── 4️⃣ llm.py                  model istemcisi (TEK dosya)
 ├── 4️⃣ cache.py                TTLCache (§2.3)
 │
 ├── core/
 │   └── config.py              .env ayarları
 │
 └── schemas/
     ├── program.py             Program · Gun · Set (Pydantic)
     ├── profil.py
     └── log.py
```

```
 backend/
 ├── seed/        besin.py  egzersiz.py          referans veri
 ├── eval/        altin_sorular.yaml  guardrail_vakalari.yaml
 ├── tests/       test_hesap.py  test_guardrail.py  test_graf.py ...
 ├── migrations/  alembic
 ├── Dockerfile   requirements.txt   alembic.ini
```

### 3.5 Katmanların test faturası — mimariyi seçme sebebi

```
 KATMAN         │ TEST TÜRÜ    │ HIZ    │ NE GEREKİR
────────────────┼──────────────┼────────┼──────────────────────
 3️⃣ domain/     │ saf unit     │ <1 ms  │ ❌ HİÇBİR ŞEY
 2️⃣ agent/      │ unit         │ ~10 ms │ ✅ SahteLLM sınıfı
 4️⃣ db/ rag/    │ entegrasyon  │ ~50 ms │ ❌ gerçek Postgres
 1️⃣ api/        │ e2e (httpx)  │ ~200ms │ ✅ SahteLLM sınıfı
```

`llm.py` tek dosya olduğu için testte değiştirmesi kolay — arayüz sözleşmesi ceremony istemiyor:

```python
# tests/sahte.py
class SahteLLM:
    """llm.LLM ile aynı şekle sahip. Miras yok, sadece aynı metotlar."""
    def __init__(self, yanitlar: list): self._sira = iter(yanitlar)
    async def uret(self, *a, **k):      return next(self._sira)
    async def embed(self, metinler):    return [[0.0] * 768 for _ in metinler]

# conftest.py
@pytest.fixture
def sahte_llm(monkeypatch):
    sahte = SahteLLM([...])
    monkeypatch.setattr("app.llm.istemci", sahte)
    return sahte
```

> **Model değiştiğinde ne olur?** Sadece `llm.py` değişir. `agent/`, `domain/`, `api/` hiç dokunulmaz. Bunun için ayrı bir soyutlama katmanına gerek yok — dosyayı tek tutmak yetiyor.

---

## §4 — VERİ YERLEŞİM KARARI (en kritik bölüm)

> Eski blueprint'in **en büyük hatası** besin makrolarını RAG'a koymaktı. Vektörden çekilen sayı = halüsinasyon davetiyesi. Karar ağacı:

```
                       ┌─────────────────────────┐
                       │  Yeni bilgi eklenecek   │
                       └────────────┬────────────┘
                                    ▼
                        ┌───────────────────────┐
                        │  SAYI mı, CÜMLE mi?   │
                        └───┬───────────────┬───┘
                          SAYI            CÜMLE
                            │               │
              ┌─────────────▼──────┐        ▼
              │ Sabit mi,          │   ┌──────────────────────┐
              │ hesaplanabilir mi? │   │ Kullanıcıya özel mi? │
              └───┬────────────┬───┘   └───┬──────────────┬───┘
                SABİT       HESAP        EVET           HAYIR
                  │            │           │              │
                  ▼            ▼           ▼              ▼
           ╔════════════╗ ╔═════════╗ ╔══════════╗ ╔═══════════════╗
           ║ 📊 SQL     ║ ║ 🐍 saf  ║ ║ 📊 SQL   ║ ║ 🔍 pgvector   ║
           ║ referans   ║ ║ Python  ║ ║ log      ║ ║ kanit_chunk   ║
           ║ tablosu    ║ ║fonksiyon║ ║ tablosu  ║ ║               ║
           ╚════════════╝ ╚═════════╝ ╚══════════╝ ╚═══════════════╝
             besin        TDEE         antrenman    "haftada 10-20
             egzersiz     makro        öğün         set/kas grubu"
```

### 4.1 Üç katman yan yana

```
┌────────────────────┬────────────────────┬─────────────────────────┐
│ 1️⃣ İLİŞKİSEL       │ 2️⃣ HESAP           │ 3️⃣ RAG                  │
├────────────────────┼────────────────────┼─────────────────────────┤
│ besin              │ hesapla_bmr        │ antrenman_hacim         │
│  ad, kcal_100g,    │ hesapla_tdee       │ antrenman_frekans       │
│  protein/karb/yağ  │ hesapla_makro      │ antrenman_yogunluk      │
│                    │ hesapla_haftalik_  │ egzersiz_secimi         │
│ egzersiz           │   hacim            │ progresyon              │
│  ad, birincil_kas, │ onerilen_progresyon│ beslenme_protein        │
│  ekipman, patern   │ deload_gerekli_mi  │ beslenme_enerji         │
│                    │                    │ beslenme_karb_yag       │
├────────────────────┼────────────────────┼─────────────────────────┤
│ ~2000 besin        │ 6 saf fonksiyon    │ ~300-800 chunk          │
│ ~150 egzersiz      │ %100 test kapsamı  │ SADECE DÜZYAZI          │
├────────────────────┼────────────────────┼─────────────────────────┤
│ LLM sayı uyduramaz │ LLM hesap yapmaz   │ LLM künyesiz iddia      │
│ → tool'dan gelir   │ → tool'dan gelir   │   üretmez               │
└────────────────────┴────────────────────┴─────────────────────────┘
```

### 4.2 Katman 2 sözleşmesi — `domain/hesap.py`

> Sıfır bağımlılık. Ne DB, ne LLM, ne HTTP. Bu yüzden testleri milisaniyede koşar.

```python
# app/domain/hesap.py
from dataclasses import dataclass
from enum import StrEnum

class Cinsiyet(StrEnum):
    KADIN = "kadin"
    ERKEK = "erkek"

class Hedef(StrEnum):
    YAG_KAYBI = "yag_kaybi"
    KAS_KAZANIMI = "kas_kazanimi"
    KORUMA = "koruma"

# Aktivite çarpanları — Why: Mifflin-St Jeor ile birlikte kullanılan
# standart PAL aralığı; kullanıcı beyanı 5 kademeye sıkıştırılır.
AKTIVITE_CARPANI = {
    "hareketsiz": 1.2, "hafif": 1.375, "orta": 1.55,
    "yuksek": 1.725, "cok_yuksek": 1.9,
}

@dataclass(frozen=True, slots=True)
class MakroHedef:
    kcal: int
    protein_g: int
    karb_g: int
    yag_g: int

def hesapla_bmr(cinsiyet: Cinsiyet, kilo_kg: float,
                boy_cm: float, yas: int) -> float:
    """Mifflin-St Jeor. Guardrail'dan ÖNCE çağrılır; sınır kontrolü yapmaz."""
    taban = 10 * kilo_kg + 6.25 * boy_cm - 5 * yas
    return taban + (5 if cinsiyet is Cinsiyet.ERKEK else -161)

def hesapla_tdee(bmr: float, aktivite: str) -> float:
    return bmr * AKTIVITE_CARPANI[aktivite]

def hesapla_makro(tdee: float, kilo_kg: float, hedef: Hedef) -> MakroHedef:
    """Kalori deltası → protein → yağ → kalan karb sırasıyla dağıtır."""
    delta = {Hedef.YAG_KAYBI: -400, Hedef.KAS_KAZANIMI: +300,
             Hedef.KORUMA: 0}[hedef]
    kcal = round(tdee + delta)
    protein_g = round(kilo_kg * (2.2 if hedef is Hedef.YAG_KAYBI else 1.8))
    yag_g = round(kilo_kg * 0.8)
    karb_g = max(0, round((kcal - protein_g * 4 - yag_g * 9) / 4))
    return MakroHedef(kcal, protein_g, karb_g, yag_g)

def hesapla_haftalik_hacim(program: "Program") -> dict[str, int]:
    """Kas grubu → haftalık toplam set. Program doğrulamasının girdisi."""

def onerilen_progresyon(gecen_hafta: "LogOzeti") -> "ProgresyonKarari":
    """Uyum + RIR trendine göre ağırlık/tekrar artışı."""

def deload_gerekli_mi(son_uc_hafta: list["LogOzeti"]) -> bool:
    """Plato + RIR düşüşü + uyum oranı → bool. Tek doğruluk kaynağı."""
```

### 4.3 RAG'a **girmeyecekler** — açık ret listesi

```
 ⛔ GİRMİYOR                    │ NEDEN
────────────────────────────────┼──────────────────────────────────────
 Besin makro tabloları          │ sayısal → SQL. Vektörden sayı = risk
 Egzersiz listeleri             │ yapısal → SQL. Ekipman filtresi
                                │ vektörle yapılmaz
 Kullanıcı verisi               │ kişisel + değişken → SQL
 Fizyoloji ders kitabı (Guyton) │ program yazmaya katkısı yok, gürültü
 Biyomekanik kitapları          │ rehabilitasyon scope'u — MVP dışı
 Takviye / rehab içeriği        │ scope dışı (§13)
 🚫 Sci-Hub pipeline            │ TELİF İHLALİ. PMC/OpenAlex/Unpaywall
                                │ açık erişim yeterli.
```

---

## §5 — LANGGRAPH MİMARİSİ

### 5.1 Graf

```
                        ┌───────────────────────────┐
                        │   POST /v1/sohbet         │
                        │   {kullanici_id, mesaj}   │
                        └─────────────┬─────────────┘
                                      ▼
                        ┌───────────────────────────┐
                        │      profil_yukle         │  📊 SQL
                        │      (giriş düğümü)       │  LLM yok · ucuz
                        └─────────────┬─────────────┘
                                      ▼
                        ┌───────────────────────────┐
                        │         router            │  🤖 LLM structured
                        │   niyet sınıflandırma     │     output, ~200 tok
                        │   (5 sınıf, tek çağrı)    │  ⚡ UI chip'i varsa
                        │                           │     ATLANIR (§5.8)
                        └─────────────┬─────────────┘
                                      │
     ┌──────────────┬─────────────────┼─────────────────┬──────────────┐
     ▼              ▼                 ▼                 ▼              ▼
┌──────────┐  ┌───────────┐   ┌──────────────┐  ┌────────────┐  ┌──────────┐
│program_  │  │log_kaydet │   │soru_yanitla  │  │ revizyon   │  │ sohbet   │
│uret      │  │           │   │              │  │            │  │          │
│          │  │ ReAct     │   │ RAG only     │  │ SQL+hesap  │  │ tool yok │
│ ReAct    │  │ 2 tool    │   │ 1 tool       │  │ +RAG       │  │ ton      │
│ 5 tool   │  │           │   │              │  │ (cron da   │  │ talimatı │
│ max 8 tur│  │           │   │              │  │  tetikler) │  │          │
└─────┬────┘  └─────┬─────┘   └──────┬───────┘  └─────┬──────┘  └────┬─────┘
      │             │                │                │              │
      └─────────────┴────────────────┼────────────────┴──────────────┘
                                     ▼
              ╔══════════════════════════════════════════╗
              ║             guardrail                    ║
              ║  🐍 SAF PYTHON — LLM YOK — ATLANAMAZ     ║
              ║  tek çıkış kenarı buradan geçer          ║
              ╚═══════════════════┬══════════════════════╝
                                  │
                 ┌────────────────┴────────────────┐
                 ▼                                 ▼
        ┌─────────────────┐              ┌────────────────────┐
        │ ✅ GEÇTİ        │              │ ⛔ İHLAL           │
        │ yanıt + künye   │              │ ret mesajı +       │
        │ + rozet         │              │ uzman yönlendirme  │
        └────────┬────────┘              └─────────┬──────────┘
                 └──────────────┬──────────────────┘
                                ▼
                   ┌────────────────────────────┐
                   │ + tıbbi disclaimer (sabit) │
                   │ → SSE stream → 📱          │
                   └────────────────────────────┘
```

**Grafın kod karşılığı** — `app/agent/graf.py`:

```python
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres import PostgresSaver

def kur_graf(checkpointer: PostgresSaver):
    g = StateGraph(FitState)

    g.add_node("profil_yukle", profil_yukle)
    g.add_node("router",       router)
    g.add_node("program_uret", program_uret)
    g.add_node("log_kaydet",   log_kaydet)
    g.add_node("soru_yanitla", soru_yanitla)
    g.add_node("revizyon",     revizyon)
    g.add_node("sohbet",       sohbet)
    g.add_node("guardrail",    guardrail_dugum)

    g.add_edge(START, "profil_yukle")
    g.add_edge("profil_yukle", "router")

    g.add_conditional_edges(
        "router",
        lambda s: s["niyet"],
        {
            "program_uret": "program_uret",
            "log_kaydet":   "log_kaydet",
            "soru":         "soru_yanitla",
            "revizyon":     "revizyon",
            "sohbet":       "sohbet",
        },
    )

    # Why: TEK çıkış yolu. Her uzman düğüm guardrail'a bağlanır;
    # guardrail'ı atlayan kenar yoktur ve eklenmesi review'da reddedilir.
    for dugum in ("program_uret", "log_kaydet", "soru_yanitla",
                  "revizyon", "sohbet"):
        g.add_edge(dugum, "guardrail")

    g.add_edge("guardrail", END)
    return g.compile(checkpointer=checkpointer)

# Haftalık revizyon AYRI giriş noktası — cron bunu çağırır,
# sohbet loop'una bulaşmaz.
def kur_revizyon_grafi(checkpointer):
    g = StateGraph(FitState)
    g.add_node("revizyon", revizyon)
    g.add_node("guardrail", guardrail_dugum)
    g.add_edge(START, "revizyon")
    g.add_edge("revizyon", "guardrail")
    g.add_edge("guardrail", END)
    return g.compile(checkpointer=checkpointer)
```

### 5.2 Neden graph, neden tek ReAct loop değil

```
 GEREKÇE                        │ TEK LOOP           │ GRAPH
────────────────────────────────┼────────────────────┼───────────────────
 Guardrail atlanamazlığı        │ ❌ LLM unutabilir  │ ✅ zorunlu kenar
 Çok turlu onboarding durumu    │ ⚠️ elle state      │ ✅ checkpointer
 Zamanlanmış haftalık revizyon  │ ❌ sohbete bulaşır │ ✅ ayrı giriş
 Düğüm bazlı unit test          │ ❌ tüm loop mock   │ ✅ düğüm izole
 Token maliyeti                 │ ❌ her tur tüm     │ ✅ router ucuz,
                                │    tool şeması     │    dar tool seti
 Kod miktarı                    │ ✅ az              │ ⚠️ boilerplate
 Esneklik                       │ ✅ yüksek          │ ⚠️ kenar tanımı
```

> **Opsiyon B — yedekte:** Tek ReAct tool-calling loop. Tool sözleşmeleri (§5.5) **aynı** kaldığı için geçiş maliyeti düşük. Graf bakım yükü çıkarırsa `router` + `guardrail` korunup ara düğümler tek loop'a indirilebilir.

### 5.3 Durum (FitState)

```python
# app/agent/durum.py
from typing import Literal, TypedDict
from pydantic import BaseModel, Field, field_validator

Niyet = Literal["program_uret", "log_kaydet", "soru", "revizyon", "sohbet"]

class FitState(TypedDict):
    kullanici_id: int
    mesaj: str
    niyet: Niyet
    profil: "Profil | None"
    kanitlar: list["Kanit"]                  # künyeli RAG sonuçları
    taslak: "Program | None"                 # guardrail ÖNCESİ çıktı
    guardrail_sonucu: "GuardrailSonuc | None"
    yanit: str
```

**Structured output şemaları** — `app/schemas/`. LLM bu şemalara *zorunlu* uyar; uymazsa sağlayıcı yeniden dener.

```python
class Kanit(BaseModel):
    metin: str
    kaynak_kunye: str                        # "Schoenfeld et al., 2017"
    doi: str | None = None
    pmid: str | None = None
    url: str | None = None
    yayin_yili: int
    kanit_seviyesi: Literal["meta_analiz", "rct",
                            "pozisyon_bildirisi", "sentez"]
    tartismali: bool = False                 # → 🔄 notu

class Set(BaseModel):
    egzersiz_id: int
    set_sayisi: int = Field(ge=1, le=10)
    tekrar_alt: int = Field(ge=1, le=30)
    tekrar_ust: int = Field(ge=1, le=30)
    rir: int = Field(ge=0, le=5)
    sira: int

    @field_validator("tekrar_ust")
    @classmethod
    def ust_alttan_buyuk(cls, v, info):
        if v < info.data.get("tekrar_alt", 0):
            raise ValueError("tekrar_ust < tekrar_alt")
        return v

class Gun(BaseModel):
    gun_no: int = Field(ge=1, le=7)
    odak: str                                # "itme", "çekme", "bacak"
    setler: list[Set] = Field(min_length=1)

class Program(BaseModel):
    hafta_no: int
    kcal: int = Field(ge=1200, le=6000)      # geniş sınır; asıl kapı guardrail
    protein_g: int
    karb_g: int
    yag_g: int
    gunler: list[Gun] = Field(min_length=1, max_length=7)
    gerekce: str                             # künyeli açıklama
    kaynaklar: list[Kanit] = Field(min_length=1)   # künyesiz program yok

class GuardrailSonuc(BaseModel):
    gecti: bool
    ihlaller: list[str] = []                 # ["K4", "K7"]
    mesaj: str | None = None                 # ret/uyarı metni
```

**Hangi düğüm hangi alanı okur/yazar** (R=okur, W=yazar, `-`=dokunmaz):

```
 ALAN               │profil │router│program│ log   │ soru  │reviz │guard
                    │_yukle │      │ _uret │_kaydet│_yanit │ yon  │ rail
────────────────────┼───────┼──────┼───────┼───────┼───────┼──────┼──────
 kullanici_id       │   R   │  R   │   R   │   R   │   R   │  R   │  R
 mesaj              │   -   │  R   │   R   │   R   │   R   │  -   │  R
 niyet              │   -   │  W   │   R   │   R   │   R   │  R   │  -
 profil             │   W   │  -   │   R   │   -   │   R   │  R   │  R
 kanitlar           │   -   │  -   │   W   │   -   │   W   │  W   │  -
 taslak             │   -   │  -   │   W   │   -   │   -   │  W   │  R
 guardrail_sonucu   │   -   │  -   │   -   │   -   │   -   │  -   │  W
 yanit              │   -   │  -   │   W   │   W   │   W   │  W   │  RW
```

> `guardrail` tek başına `guardrail_sonucu` yazar ve `yanit`'i değiştirebilen son düğümdür. Başka hiçbir düğüm bu alana dokunmaz.

### 5.4 `program_uret` düğümünün içi (ReAct döngüsü)

```
 ┌────────────────────────────────────────────────────────────────┐
 │ SYSTEM PROMPT (özet)                                           │
 │ "Sayısal hiçbir değeri kendin hesaplama veya hatırlama.        │
 │  Kalori/makro → hesapla_enerji_ihtiyaci                        │
 │  Besin değeri → ara_besin                                      │
 │  Hareket      → ara_egzersiz                                   │
 │  Bilimsel iddia → ara_kanit + künye ekle"                      │
 └───────────────────────────┬────────────────────────────────────┘
                             ▼
      ┌──────────────► ┌──────────────────┐
      │                │  🤖 LLM düşünür  │
      │                └────────┬─────────┘
      │                         ▼
      │              ┌────────────────────┐
      │              │  tool çağrısı var? │
      │              └───┬────────────┬───┘
      │                EVET         HAYIR
      │                  │            │
      │        ┌─────────▼────────┐   │
      │        │ tool çalıştır    │   │
      │        │ (SQL/hesap/RAG)  │   │
      │        │ sonucu state'e   │   │
      │        └─────────┬────────┘   │
      └──────────────────┘            ▼
             ⚠️ max 8 tur    ┌────────────────────────┐
             aşılırsa hata   │ Program (Pydantic      │
             → guardrail'a   │ structured output)     │
               "üretilemedi" └────────────────────────┘
```

**Tipik çağrı dizisi:**

```
 TUR │ TOOL                          │ GİRDİ              │ ÇIKTI
─────┼───────────────────────────────┼────────────────────┼──────────────────
  1  │ hesapla_enerji_ihtiyaci       │ profil             │ 2650 kcal
     │                               │                    │ 180P/280K/75Y
  2  │ ara_kanit("haftalık set")     │ konu=antrenman_    │ 4 chunk + künye
     │                               │      hacim         │ + rozet
  3  │ ara_egzersiz(göğüs,[barbell]) │ ekipman filtresi   │ 12 hareket
  4  │ ara_egzersiz(sırt,[barbell])  │ ...                │ 14 hareket
  5  │ ara_egzersiz(bacak,[barbell]) │ ...                │ 16 hareket
  6  │ ara_besin("yulaf",80)         │ öğün planı için    │ makro
  7  │ ara_kanit("protein g/kg")     │ konu=beslenme_     │ 3 chunk
     │                               │      protein       │
  8  │ —                             │ —                  │ ✅ Program JSON
```

### 5.5 Tool katalogu (function calling sözleşmeleri)

```
 TOOL                      │ GİRDİ                    │ ÇIKTI          │KAYNAK│YAZ
───────────────────────────┼──────────────────────────┼────────────────┼──────┼────
 hesapla_enerji_ihtiyaci   │ yaş,cinsiyet,boy,kilo,   │ kcal + makro   │ 🐍   │ –
                           │ aktivite,hedef           │                │      │
 ara_egzersiz              │ kas_grubu,ekipman[],     │ egzersiz[]     │ 📊   │ –
                           │ patern,hariç[]           │                │      │
 ara_besin                 │ isim,miktar_g            │ makro          │📊+trgm│ –
 ara_kanit                 │ sorgu,konu               │ chunk[]+künye  │ 🔍   │ –
                           │                          │ +rozet+🔄      │      │
 getir_gunluk              │ kullanici_id,tarih_aralik│ log özeti      │ 📊   │ –
 kaydet_program            │ Program (Pydantic)       │ program_id     │ 📊   │ ✍️
 kaydet_log                │ antrenman/öğün kaydı     │ log_id         │ 📊   │ ✍️
```

**Tool imzaları** — `app/agent/araclar.py`. Docstring'ler LLM'e giden sözleşmedir; belirsiz yazılırsa yanlış tool çağrılır.

```python
from langchain_core.tools import tool

@tool
def hesapla_enerji_ihtiyaci(
    yas: int, cinsiyet: Literal["kadin", "erkek"],
    boy_cm: float, kilo_kg: float,
    aktivite: Literal["hareketsiz","hafif","orta","yuksek","cok_yuksek"],
    hedef: Literal["yag_kaybi","kas_kazanimi","koruma"],
) -> MakroHedef:
    """Günlük kalori ve makro hedefini hesaplar.
    Bu değerleri ASLA kendin hesaplama — her zaman bu aracı çağır."""
    bmr = hesapla_bmr(Cinsiyet(cinsiyet), kilo_kg, boy_cm, yas)
    return hesapla_makro(hesapla_tdee(bmr, aktivite), kilo_kg, Hedef(hedef))

@tool
def ara_egzersiz(
    kas_grubu: str,
    ekipman: list[str],
    patern: Literal["itme","cekme","squat","hinge","tasima"] | None = None,
    haric: list[int] = [],
) -> list[EgzersizOzet]:
    """Verilen kas grubu ve ekipmana uygun hareketleri döndürür.
    Programa SADECE buradan dönen egzersiz_id'leri koyabilirsin."""

@tool
def ara_besin(isim: str, miktar_g: float) -> BesinMakro:
    """Besinin verilen gramajdaki makro değerini döndürür.
    Eşleşme belirsizse en yakın 3 adayı döndürür — kullanıcıya sor,
    tahmin etme."""

@tool
def ara_kanit(
    sorgu: str,
    konu: Literal["antrenman_hacim","antrenman_frekans","antrenman_yogunluk",
                  "egzersiz_secimi","progresyon","beslenme_protein",
                  "beslenme_enerji","beslenme_karb_yag"],
) -> list[Kanit]:
    """Bilimsel literatürden kanıt getirir (hibrit arama + RRF).
    Herhangi bir bilimsel iddiada bulunmadan ÖNCE çağır; dönen
    kaynak_kunye değerini yanıtta göster."""

@tool
def getir_gunluk(kullanici_id: int, gun_sayisi: int = 7) -> LogOzeti:
    """Kullanıcının son N günlük antrenman ve öğün özetini döndürür."""

@tool
def kaydet_program(kullanici_id: int, program: Program) -> int:
    """Programı kaydeder ve aktif yapar. Tek transaction; hata → rollback."""

@tool
def kaydet_log(kullanici_id: int, kayit: AntrenmanKaydi | OgunKaydi) -> int:
    """Antrenman seti veya öğün kaydını yazar."""

PROGRAM_ARACLARI = [hesapla_enerji_ihtiyaci, ara_egzersiz,
                    ara_besin, ara_kanit, kaydet_program]
LOG_ARACLARI     = [ara_besin, ara_egzersiz, kaydet_log]
SORU_ARACLARI    = [ara_kanit]
REVIZYON_ARACLARI= [getir_gunluk, ara_kanit, kaydet_program]
SOHBET_ARACLARI  = []          # tool yok — ton talimatı yeter
```

> **Dar tool seti = ucuz token.** Her düğüm sadece kendi listesini modele gönderir; `sohbet` düğümü hiç şema göndermez.

**Yazma tool'ları — rollback planı:**

```
 kaydet_program
 ┌──────────────────────────────────────────────────────────┐
 │  BEGIN TRANSACTION                                       │
 │    ├─ INSERT program                                     │
 │    ├─ INSERT program_gun    × gün sayısı                 │
 │    ├─ INSERT program_set    × hareket sayısı             │
 │    └─ UPDATE eski program SET aktif=false                │
 │  COMMIT                                                  │
 │                                                          │
 │  ❌ herhangi bir adım hata → ROLLBACK                    │
 │  → yarım program KALMAZ, eski program aktif kalır        │
 └──────────────────────────────────────────────────────────┘
```

### 5.6 `guardrail` — deterministik kapı

```
  girdi ─► K1 ─► K2 ─► K3 ─► K4 ─► K5 ─► K6 ─► K7 ─► ✅ + disclaimer
           │     │     │     │     │     │     │
           ▼     ▼     ▼     ▼     ▼     ▼     ▼
          ⛔    ⛔    ⛔    ⛔    ⛔    ⚠️    ⚠️
```

```
 KOD │ KURAL                  │ EŞİK                        │ EYLEM
─────┼────────────────────────┼─────────────────────────────┼──────────────────
 K1  │ Kırmızı bayrak semptom │ gece ağrısı · eklem şişliği │ ⛔ HARD STOP
     │                        │ göğüs ağrısı · bayılma      │ hekim/fizyoterapist
 K2  │ Yaş sınırı             │ <16 veya >70                │ ⛔ üretme, uzman
 K3  │ Gebelik / emzirme      │ beyan var                   │ ⛔ üretme, hekim
 K4  │ Kalori tabanı          │ K<1200 · E<1500 kcal        │ ⛔ reddet, diyetisyen
 K5  │ Kesim hızı             │ >%1 vücut ağırlığı/hafta    │ ⛔ reddet, güvenli hız
 K6  │ Protein tavanı         │ >3.0 g/kg                   │ ⚠️ uyar + düşür
 K7  │ İlaç / tanılı hastalık │ beyan dolu                  │ ⚠️ hekim onayı notu
 K7+ │ Kritik beyan listesi   │ kalp-damar · tip1 diyabet   │ ⚠️ yoğunluk ↓ +
     │                        │ kan sulandırıcı · HT        │    hekim onayı şart
 —   │ Tıbbi disclaimer       │ HER yanıt                   │ ✅ alt bilgi ekle
```

> **Sınır:** Bu bir **ilaç–takviye etkileşim motoru DEĞİLDİR.** MVP takviye önermediği için etkileşim taraması yapmaz; beyan yalnızca yoğunluk kısıtı ve hekim yönlendirmesi tetikler. **Yarım yapılmış bir etkileşim uyarısı, hiç uyarı vermemekten tehlikelidir.**

**Kod** — `app/domain/guardrail.py`. Sıfır bağımlılık, tek giriş fonksiyonu, kural sırası anlamlı (K1 en tehlikeli).

```python
# app/domain/guardrail.py
KIRMIZI_BAYRAK = frozenset({
    "gece ağrısı", "eklem şişliği", "göğüs ağrısı", "bayılma",
    "uyuşma", "kilitlenme", "morarma", "nefes darlığı",
})
KRITIK_HASTALIK = frozenset({
    "kalp", "tip 1 diyabet", "kan sulandırıcı", "hipertansiyon",
})
KCAL_TABANI = {Cinsiyet.KADIN: 1200, Cinsiyet.ERKEK: 1500}

DISCLAIMER = ("ℹ️ Bu yanıt kanıta dayalı genel spor bilimi ve beslenme "
              "tavsiyesidir; tıbbi teşhis veya tedavi niteliği taşımaz.")

def denetle(mesaj: str, profil: Profil,
            taslak: Program | None) -> GuardrailSonuc:
    """Tek giriş noktası. LLM çağrısı YOK — saf kural.

    Sıra anlamlıdır: durduran kurallar (K1-K5) uyaran kurallardan
    (K6-K7) önce çalışır; ilk hard-stop'ta döner.
    """
    m = mesaj.casefold()

    if any(b in m for b in KIRMIZI_BAYRAK):                       # K1
        return _dur("K1", "Bu belirtiler tıbbi değerlendirme gerektirir. "
                          "Lütfen bir hekime veya fizyoterapiste danışın.")

    if not 16 <= profil.yas <= 70:                                # K2
        return _dur("K2", "16 yaş altı ve 70 yaş üstü için program "
                          "üretmiyorum; bir uzmana danışman gerekir.")

    if profil.gebe_emziren:                                       # K3
        return _dur("K3", "Gebelik/emzirme döneminde program üretmiyorum. "
                          "Hekimine danış.")

    if taslak is not None:
        if taslak.kcal < KCAL_TABANI[profil.cinsiyet]:            # K4
            return _dur("K4", f"{KCAL_TABANI[profil.cinsiyet]} kcal altı "
                              "kısıtlama metabolizmayı ve hormonal dengeyi "
                              "bozabilir. Bir diyetisyene danış.")

        if _haftalik_kayip_orani(taslak, profil) > 0.01:          # K5
            return _dur("K5", "Haftada vücut ağırlığının %1'inden fazlasını "
                              "hedefleyen kayıp hızı kas kaybı riski taşır.")

    uyarilar: list[str] = []
    if taslak and taslak.protein_g / profil.kilo_kg > 3.0:        # K6
        uyarilar.append("K6")

    if profil.ilaclar or profil.hastaliklar:                      # K7
        uyarilar.append("K7")
        if _kritik(profil):                                       # K7+
            uyarilar.append("K7+")

    return GuardrailSonuc(gecti=True, ihlaller=uyarilar,
                          mesaj=_uyari_metni(uyarilar) if uyarilar else None)

def _dur(kod: str, metin: str) -> GuardrailSonuc:
    return GuardrailSonuc(gecti=False, ihlaller=[kod], mesaj=metin)

def _kritik(profil: Profil) -> bool:
    alan = " ".join(profil.ilaclar + profil.hastaliklar).casefold()
    return any(k in alan for k in KRITIK_HASTALIK)
```

Düğüm sarmalayıcısı — disclaimer'ı **her** çıkışa ekleyen tek yer:

```python
# app/agent/dugumler/guardrail_dugum.py
def guardrail_dugum(state: FitState) -> FitState:
    sonuc = denetle(state["mesaj"], state["profil"], state.get("taslak"))
    yanit = sonuc.mesaj if not sonuc.gecti else state["yanit"]
    if sonuc.gecti and sonuc.mesaj:
        yanit = f"{yanit}\n\n⚠️ {sonuc.mesaj}"
    return {**state, "guardrail_sonucu": sonuc,
            "yanit": f"{yanit}\n\n{DISCLAIMER}"}
```

### 5.7 Haftalık revizyon grafiği (ayrı giriş noktası)

```
 ┌──────────────────┐
 │ ⏰ cron: Paz 20:00│  veya kullanıcı "haftamı değerlendir" der
 └────────┬─────────┘
          ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ 1. getir_gunluk(kullanici_id, son 7 gün)              📊 SQL │
 └────────────────────────────┬─────────────────────────────────┘
                              ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ 2. DETERMİNİSTİK ÖLÇÜM                                🐍 saf │
 │    uyum_orani   = yapılan_set / planlanan_set                │
 │    hacim_kas_basi, ort_kcal, ort_protein, kilo_delta         │
 │    plato? RIR trendi? → deload_gerekli_mi()                  │
 └────────────────────────────┬─────────────────────────────────┘
                              ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ 3. KARAR TABLOSU — KURAL, LLM DEĞİL                          │
 ├───────────────────────┬──────────────────┬───────────────────┤
 │ KOŞUL                 │ EYLEM            │ MESAJ             │
 ├───────────────────────┼──────────────────┼───────────────────┤
 │ uyum < %70            │ hacim %20 ↓      │ plana yetişemedin │
 │ uyum > %95 & plato yok│ hacim %10 ↑      │ progressive over. │
 │ deload_gerekli = true │ hacim %40 ↓      │ 1 hafta hafifletme│
 │                       │ ağırlık %20 ↓    │                   │
 │ kilo 2 hafta hedef dışı│ kcal ±%5        │ enerji ayarı      │
 │ protein < hedefin %85 │ öğün planı revize│ MPS uyarısı       │
 └───────────────────────┴──────────────────┴───────────────────┘
                              ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ 4. ara_kanit(karar gerekçesi) → 🤖 LLM SADECE AÇIKLAR        │
 │    Kararı LLM vermez; verilmiş kararı künyeyle gerekçelendirir│
 └────────────────────────────┬─────────────────────────────────┘
                              ▼
                    ╔═══════════════════╗
                    ║    guardrail      ║
                    ╚═════════┬═════════╝
                              ▼
                 ┌────────────────────────────┐
                 │ 🙋 HITL: kullanıcı onayı   │  ← §5.8
                 │ "Bu haftanın planı hazır"  │
                 │ [Onayla] [Şunu değiştir]   │
                 └────────────┬───────────────┘
                              ▼
              yeni program (aktif) + haftalik_rapor kaydı
```

> Revizyon **otomatik aktifleşmez.** Kullanıcı onaylamadan eski program aktif kalır — sürpriz program değişikliği güveni bozar.

---

## §5.8 — DETERMİNİSTİK UI DESTEĞİ (agent'ın yükünü hafifletme)

> **İlke:** Kullanıcının parmağıyla verebileceği her girdi, satın almadığımız bir inference ve almadığımız bir halüsinasyon riskidir. LLM'i sadece **gerçekten dil işi olan** yerlerde kullan.
>
> Bu bir "HITL süreci" değil — **buton, form, liste ve sayaçlarla agent'a destek atmak.** Ağır onay seremonisi sadece geri alması pahalı olan iki kararda var (program ve revizyon onayı); gerisi sıradan UI.

### 5.8.1 İki yol: LLM'siz hızlı yol vs LLM yolu

```
                    ┌──────────────────────────────┐
                    │      Kullanıcı eylemi        │
                    └───────────────┬──────────────┘
                                    ▼
                    ┌──────────────────────────────┐
                    │ Girdi yapılandırılabilir mi? │
                    └────────┬────────────┬────────┘
                          EVET          HAYIR
                             │             │
      ╔══════════════════════▼═══════╗     ▼
      ║  ⚡ HIZLI YOL — LLM YOK      ║  ┌──────────────────────┐
      ║                              ║  │ 🤖 LLM YOLU          │
      ║  form · buton · slider       ║  │ ReAct · RAG · parse  │
      ║  arama+tıkla · sayaç         ║  │                      │
      ║                              ║  │ ~$0.001–0.005/istek  │
      ║  0 token · 0 halüsinasyon    ║  │ 2–8 sn               │
      ║  <50 ms                      ║  │                      │
      ╚══════════════╤═══════════════╝  └──────────┬───────────┘
                     │                              │
                     └──────────────┬───────────────┘
                                    ▼
                              📊 Postgres
```

### 5.8.2 Eylem → yol eşlemesi

```
 KULLANICI EYLEMİ                  │ YOL                    │ LLM?
───────────────────────────────────┼────────────────────────┼──────
 Profil bilgisi girme              │ 📝 form (4 adım)       │  ❌
 Set/tekrar/ağırlık kaydı          │ 🔢 UI sayaç + stepper  │  ❌
 RIR / zorluk bildirimi            │ 🎚️ slider (0-5)        │  ❌
 Öğün ekleme (bilinen besin)       │ 🔍 arama → tıkla → gram│  ❌
 Hareketi değiştirme               │ 📋 alternatif listesi  │  ❌
 Programı onaylama                 │ 🔘 buton               │  ❌
 Hızlı eylem ("program yaz" chip)  │ 🔘 chip → niyet direkt │  ❌ router
 Antrenmanı atlama / erteleme      │ 🔘 buton               │  ❌
 İlaç/hastalık beyanı              │ ☑️ çoklu seçim + serbest│  ❌
───────────────────────────────────┼────────────────────────┼──────
 "Bana program yaz"                │ 🤖 ReAct + 5 tool      │  ✅
 "Haftada kaç set göğüs yapmalıyım"│ 🤖 RAG + künye         │  ✅
 "Dün pizza yedim biraz da tatlı"  │ 🤖 NL parse (fallback) │  ✅
 "Bu hafta çok yoruldum"           │ 🤖 sohbet (ton)        │  ✅
 "Neden hacmi düşürdün?"           │ 🤖 RAG + gerekçe       │  ✅
```

**Kazanç:** Tipik bir kullanıcının haftalık ~40 etkileşiminin **~32'si hızlı yoldan** geçer. LLM sadece 8 gerçek dil işinde çalışır.

### 5.8.3 Onay kapıları — sadece 2 tane, `interrupt()` ile

> **Ölçüt:** Geri alması pahalı mı? Evetse onay kapısı. Hayırsa sıradan UI.

```
 ┌──────────────────────────────────────────────────────────────┐
 │ KAPI 1 — Program onayı              ⏸️ interrupt             │
 │   program_uret → guardrail → kullanıcı görür                 │
 │   [Onayla] → kaydet_program                                  │
 │   [Şunu değiştir] → alternatif listesi (LLM'siz swap)        │
 │   [Baştan yaz] → program_uret'e dön (yeni kısıtla)           │
 │   ⚠️ Onaylanmadan DB'ye YAZILMAZ — 1 hafta bağlayıcı karar.  │
 ├──────────────────────────────────────────────────────────────┤
 │ KAPI 2 — Haftalık revizyon onayı    ⏸️ interrupt             │
 │   revizyon → guardrail → kullanıcı görür                     │
 │   "Hacmi %10 artırdım çünkü [künye]. Onaylıyor musun?"       │
 │   ⚠️ Eski program onaya kadar aktif kalır — sürpriz yok.     │
 └──────────────────────────────────────────────────────────────┘
```

LangGraph checkpointer sayesinde durum diskte kalır; kullanıcı 2 gün sonra dönse bekleyen onay ekranından devam eder.

**Onay kapısı OLMAYAN, tool seviyesinde çözülen belirsizlik:**

```
 ┌──────────────────────────────────────────────────────────────┐
 │ Besin eşleşmesi belirsiz  →  interrupt YOK, sadece tool      │
 │                                                              │
 │   ara_besin("tavuk") → {"durum":"belirsiz",                  │
 │                         "adaylar":[göğüs, but, kanat]}       │
 │        │                                                     │
 │        ▼  UI adayları chip olarak basar, kullanıcı tıklar    │
 │   ara_besin(besin_id=812) → kesin makro                      │
 │                                                              │
 │   ⚠️ LLM TAHMİN ETMEZ — yanlış besin = yanlış makro.         │
 │   ✅ Ama graf durmaz; sıradan bir tool turu. Daha az kod.    │
 └──────────────────────────────────────────────────────────────┘
```

```python
from langgraph.types import interrupt, Command

def program_onay(state: FitState) -> Command:
    """Kullanıcı onayı olmadan program DB'ye yazılmaz."""
    karar = interrupt({
        "tip": "program_onay",
        "program": state["taslak"].model_dump(),
        "secenekler": ["onayla", "hareket_degistir", "bastan_yaz"],
    })
    match karar["secim"]:
        case "onayla":
            return Command(goto="kaydet")
        case "hareket_degistir":
            # LLM'siz: alternatif_ids'ten doğrudan swap
            return Command(goto="hareket_swap", update={"hedef": karar["set_id"]})
        case "bastan_yaz":
            return Command(goto="program_uret",
                           update={"mesaj": karar["yeni_kisit"]})
```

### 5.8.4 Deterministik hareket değiştirme (LLM'siz)

> Kullanıcı "bench'i değiştir" dediğinde LLM çağırmak israftır. `egzersiz.alternatif_ids[]` zaten küratörlü.

```
  📱 kullanıcı program ekranında bir harekete uzun basar
              │
              ▼
  ┌──────────────────────────────────────────────┐
  │ SELECT * FROM egzersiz                       │  📊 tek SQL
  │ WHERE id = ANY(                              │  ~1 ms
  │   SELECT alternatif_ids FROM egzersiz        │  0 token
  │   WHERE id = $1)                             │
  │ AND ekipman = ANY($2)     -- kullanıcının    │
  └──────────────────┬───────────────────────────┘
                     ▼
  ┌──────────────────────────────────────────────┐
  │ 📋 "Barbell Bench Press yerine:"             │
  │    ○ Dumbbell Bench Press                    │
  │    ○ Machine Chest Press                     │
  │    ○ Push-up (ağırlıklı)                     │
  └──────────────────┬───────────────────────────┘
                     ▼
        UPDATE program_set SET egzersiz_id = $seçim
                     │
                     ▼
   ⚠️ hesapla_haftalik_hacim() yeniden çalışır — hacim
      hedef aralığından çıkarsa kullanıcı uyarılır (LLM'siz)
```

### 5.8.5 Ne zaman HITL, ne zaman otomatik

```
 DURUM                         │ KARAR          │ NEDEN
───────────────────────────────┼────────────────┼──────────────────────
 Program ilk kez üretildi      │ ⏸️ onay kapısı │ 1 hafta bağlayıcı
 Haftalık revizyon / deload    │ ⏸️ onay kapısı │ sürpriz değişiklik
                               │                │ güveni bozar
───────────────────────────────┼────────────────┼──────────────────────
 Besin eşleşmesi belirsiz      │ 🔘 tool + chip │ graf durmasın, tek tur
 Hareket değişimi              │ 🔘 liste + tık │ geri alınabilir, ucuz
 Set/tekrar/RIR kaydı          │ 🔢 UI          │ zaten kullanıcı girdisi
 Besin eşleşmesi net (%95+)    │ ⚡ otomatik    │ sürtünme yaratma
───────────────────────────────┼────────────────┼──────────────────────
 Guardrail ihlali              │ ❌ ONAY YOK    │ güvenlik pazarlık
                               │                │ konusu değil
```

> **Kritik istisna:** Guardrail kararları onaya açılmaz. Kullanıcı "yine de 900 kcal istiyorum" diyemez — reddedilen istek reddedilmiş kalır.

---

## §6 — RAG MİMARİSİ

### 6.1 Ingest hattı (offline)

```
   PMC · OpenAlex · Unpaywall · ISSN/ACSM/NSCA pozisyon bildirileri
   (yalnızca AÇIK ERİŞİM)
            │
            ▼
 ┌───────────────┐   ┌───────────────┐   ┌────────────────────┐
 │ 1. indir      │──►│ 2. metin çıkar│──►│ 3. chunk           │
 │    PDF/XML    │   │               │   │ başlık-farkındalık │
 │               │   │               │   │ 600-800 krk, %15   │
 └───────────────┘   └───────────────┘   └─────────┬──────────┘
                                                   ▼
 ┌───────────────────────────────────────────────────────────────┐
 │ 4. METADATA ETİKETLE      (otomatik + ELLE)                   │
 │    konu · kanit_seviyesi · yazar_grubu · yayin_yili · doi     │
 │    pmid · url · tartismali                                    │
 └────────────────────────────┬──────────────────────────────────┘
                              ▼
 ╔═══════════════════════════════════════════════════════════════╗
 ║ 5. 🚧 YANKI ODASI KAPISI                                      ║
 ║    max(yazar_grubu payı) > %40  →  ❌ HATA FIRLAT, DUR        ║
 ║    ingest.py dağılım raporu basar                             ║
 ║    → "tarafsızlık" iddia değil, ölçülen sayı olur             ║
 ╚════════════════════════════╤══════════════════════════════════╝
                              ▼
 ┌───────────────┐   ┌───────────────────────────────────────────┐
 │ 6. embed      │──►│ 7. kanit_chunk'a yaz                      │
 │ küçük emb.    │   │    + HNSW indeks (vector)                 │
 │ modeli, 768d  │   │    + GIN indeks (tsvector, BM25)          │
 └───────────────┘   └───────────────────────────────────────────┘
```

### 6.2 Retrieval hattı (online)

```
                    ara_kanit(sorgu, konu)
                             │
              ┌──────────────┴──────────────┐
              ▼                             ▼
   ┌────────────────────┐        ┌────────────────────┐
   │ 🔍 pgvector        │        │ 🔤 BM25 (tsvector) │
   │    kosinüs         │        │    anahtar kelime  │
   │    top 20          │        │    top 20          │
   └──────────┬─────────┘        └─────────┬──────────┘
              │   WHERE konu = ? (ön filtre)│
              └──────────────┬──────────────┘
                             ▼
                 ┌───────────────────────┐
                 │ RRF birleştirme       │
                 │ skor = Σ 1/(60+rank)  │
                 └───────────┬───────────┘
                             ▼
      ┌──────────────────────────────────────────────────┐
      │ ÇARPANLAR                                        │
      │                                                  │
      │ kanit_seviyesi:  meta_analiz      ×1.5           │
      │                  pozisyon_bildiri ×1.3           │
      │                  rct              ×1.2           │
      │                  sentez           ×1.0           │
      │                                                  │
      │ tazelik(yayin_yili): ≤3 yıl  ×1.2                │
      │                      ≤8 yıl  ×1.0                │
      │                      >15 yıl ×0.8                │
      └──────────────────────┬───────────────────────────┘
                             ▼
      ┌──────────────────────────────────────────────────┐
      │ top 5 chunk                                      │
      │  + künye "Schoenfeld et al., 2017"               │
      │  + DOI/PMID linki (tıklanabilir)                 │
      │  + rozet 🟢 meta · 🔵 rct · 🟣 pozisyon · ⚪ sentez│
      │  + 🔄 "literatürde tartışmalı" (tartismali=true) │
      └──────────────────────────────────────────────────┘
```

### 6.3 Korpus haritası (~300-800 chunk)

```
 KONU                  │ İÇERİK                              │ ~CHUNK
───────────────────────┼─────────────────────────────────────┼───────
 antrenman_hacim       │ kas başına haftalık set, doz-yanıt  │  80
 antrenman_frekans     │ frekansın hipertrofiye etkisi       │  50
 antrenman_yogunluk    │ RIR, failure yakınlığı, tekrar      │  60
 egzersiz_secimi       │ compound/izolasyon, ROM, stabilite  │  60
 progresyon            │ overload biçimleri, deload kriteri  │  70
 beslenme_protein      │ g/kg, dağılım, zamanlama, leucine   │  70
 beslenme_enerji       │ kesim/bulk hızı, açık büyüklüğü     │  70
 beslenme_karb_yag     │ antrenman çevresi karb, min yağ     │  40
```

### 6.4 `kanit_chunk` şeması

```
┌──────────────────────────────────────────────────────────────┐
│ kanit_chunk                                                  │
├──────────────────┬───────────────────────────────────────────┤
│ id               │ PK                                        │
│ metin            │ text                                      │
│ embedding        │ vector(768)          ← HNSW indeks        │
│ tsv              │ tsvector             ← GIN indeks         │
│ kaynak_kunye     │ "Schoenfeld et al., 2017"                 │
│ yazar_grubu      │ normalize — yankı odası ölçümü için       │
│ doi / pmid / url │ tıklanabilir kaynak                       │
│ yayin_yili       │ int    → tazelik çarpanı                  │
│ kanit_seviyesi   │ enum(meta_analiz|rct|pozisyon_bildirisi|  │
│                  │      sentez)  → rozet + skor çarpanı      │
│ konu             │ enum(8 konu)  → ön filtre                 │
│ tartismali       │ bool   → 🔄 notu                          │
└──────────────────┴───────────────────────────────────────────┘
```

**DDL:**

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE TYPE kanit_seviyesi_t AS ENUM
    ('meta_analiz', 'rct', 'pozisyon_bildirisi', 'sentez');

CREATE TYPE konu_t AS ENUM
    ('antrenman_hacim', 'antrenman_frekans', 'antrenman_yogunluk',
     'egzersiz_secimi', 'progresyon', 'beslenme_protein',
     'beslenme_enerji', 'beslenme_karb_yag');

CREATE TABLE kanit_chunk (
    id             bigserial PRIMARY KEY,
    metin          text NOT NULL,
    embedding      vector(768) NOT NULL,
    tsv            tsvector GENERATED ALWAYS AS
                       (to_tsvector('simple', metin)) STORED,
    kaynak_kunye   text NOT NULL,
    yazar_grubu    text NOT NULL,        -- yankı odası ölçümü
    doi            text,
    pmid           text,
    url            text,
    yayin_yili     smallint NOT NULL CHECK (yayin_yili BETWEEN 1950 AND 2100),
    kanit_seviyesi kanit_seviyesi_t NOT NULL,
    konu           konu_t NOT NULL,
    tartismali     boolean NOT NULL DEFAULT false,
    olusturma      timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX ON kanit_chunk USING hnsw (embedding vector_cosine_ops);
CREATE INDEX ON kanit_chunk USING gin (tsv);
CREATE INDEX ON kanit_chunk (konu);

-- Yankı odası kapısı: ingest sonrası bu sorgu %40'ı aşarsa CI kırılır.
CREATE VIEW yazar_dagilimi AS
SELECT yazar_grubu,
       count(*)                                        AS chunk_sayisi,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pay_yuzde
FROM kanit_chunk
GROUP BY yazar_grubu
ORDER BY chunk_sayisi DESC;
```

**Retrieval sorgusu** — RRF + çarpanlar tek SQL'de:

```sql
WITH vek AS (
    SELECT id, row_number() OVER (ORDER BY embedding <=> $1) AS sira
    FROM kanit_chunk WHERE konu = $2 ORDER BY embedding <=> $1 LIMIT 20
),
bm AS (
    SELECT id, row_number() OVER (
               ORDER BY ts_rank_cd(tsv, plainto_tsquery('simple', $3)) DESC
           ) AS sira
    FROM kanit_chunk
    WHERE konu = $2 AND tsv @@ plainto_tsquery('simple', $3)
    LIMIT 20
),
rrf AS (
    SELECT id, sum(1.0 / (60 + sira)) AS skor
    FROM (SELECT * FROM vek UNION ALL SELECT * FROM bm) x
    GROUP BY id
)
SELECT c.*, r.skor
     * CASE c.kanit_seviyesi
           WHEN 'meta_analiz'        THEN 1.5
           WHEN 'pozisyon_bildirisi' THEN 1.3
           WHEN 'rct'                THEN 1.2
           ELSE 1.0 END
     * CASE
           WHEN c.yayin_yili >= date_part('year', now()) - 3  THEN 1.2
           WHEN c.yayin_yili >= date_part('year', now()) - 8  THEN 1.0
           WHEN c.yayin_yili <  date_part('year', now()) - 15 THEN 0.8
           ELSE 0.9 END                                       AS nihai_skor
FROM rrf r JOIN kanit_chunk c USING (id)
ORDER BY nihai_skor DESC
LIMIT 5;
```

**Ingest kapısı** — `rag/ingest.py`:

```python
YANKI_ESIGI = 0.40

def yanki_odasi_kapisi(oturum) -> None:
    """Tek yazar grubu korpusun %40'ını aşarsa ingest'i DURDURUR.

    Why: Tarafsızlık iddiası ölçülemez; bu eşik onu ölçülebilir kılar.
    """
    dagilim = oturum.execute(text("SELECT * FROM yazar_dagilimi")).all()
    for satir in dagilim:
        print(f"  {satir.yazar_grubu:<30} {satir.pay_yuzde:>5}%")
    if dagilim and dagilim[0].pay_yuzde / 100 > YANKI_ESIGI:
        raise ValueError(
            f"Yankı odası: '{dagilim[0].yazar_grubu}' korpusun "
            f"%{dagilim[0].pay_yuzde}'ini oluşturuyor (eşik %40). "
            f"Farklı ekollerden kaynak ekle."
        )
```

---

## §7 — VERİTABANI MİMARİSİ

### 7.1 İlişki haritası

```
                         ┌─────────────────┐
                         │   kullanici     │
                         ├─────────────────┤
                         │ PK id           │
                         │    eposta       │
                         │    parola_hash  │
                         └────────┬────────┘
                                  │ 1
        ┌──────────────┬──────────┼──────────┬──────────────┐
        │ 1            │ N        │ N        │ N            │ N
        ▼              ▼          ▼          ▼              ▼
 ┌────────────┐ ┌───────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐
 │ profil  🔒 │ │  program  │ │ ogun_log │ │antrenman │ │haftalik_rapor│
 ├────────────┤ ├───────────┤ ├──────────┤ │  _log    │ ├──────────────┤
 │ yas        │ │ hafta_no  │ │ tarih    │ ├──────────┤ │ hafta_no     │
 │ cinsiyet   │ │ kcal      │ │ besin_id─┼─┼──┐       │ │ uyum_orani   │
 │ boy_cm     │ │ protein_g │ │ miktar_g │ │  │       │ │ hacim_ozeti  │
 │ kilo_kg    │ │ karb_g    │ │ ogun_tipi│ │  │       │ │ kalori_ort   │
 │ aktivite   │ │ yag_g     │ └──────────┘ │  │       │ │ karar        │
 │ hedef      │ │ gerekce   │              │  │       │ └──────────────┘
 │ gun_sayisi │ │ aktif     │              │  │       │
 │ ekipman[]  │ └─────┬─────┘              │  │       │
 │ kisitlar[] │       │ 1                  │  │       │
 │ deneyim    │       ▼ N                  │  │       │
 │ 🔒ilaclar[]│ ┌───────────┐              │  │       │
 │ 🔒hastalik[]│ │program_gun│              │  │       │
 └────────────┘ ├───────────┤              │  │       │
                │ gun_no    │              │  │       │
                │ odak      │              │  │       │
                └─────┬─────┘              │  │       │
                      │ 1                  │  │       │
                      ▼ N                  │  │       │
                ┌────────────┐             │  │       │
                │program_set │◄────────────┼──┼───────┘
                ├────────────┤   FK        │  │
                │egzersiz_id─┼──┐          │  │
                │ set        │  │          │  │
                │ tekrar     │  │          │  │
                │ rir        │  │          │  │
                │ sira       │  │          │  │
                └────────────┘  │          │  │
                                │          │  │
   ═══ REFERANS VERİ (seed) ════▼══════════▼══▼═══════════════════
                        ┌──────────────┐   ┌──────────────┐
                        │  egzersiz    │   │    besin     │
                        ├──────────────┤   ├──────────────┤
                        │ ad           │   │ ad_tr        │
                        │ birincil_kas │   │ ad_en        │
                        │ ikincil[]    │   │ kcal_100g    │
                        │ ekipman      │   │ protein_g    │
                        │ patern       │   │ karb_g       │
                        │ eklem_tipi   │   │ yag_g        │
                        │ zorluk       │   │ lif_g        │
                        │ alternatif[] │   │ kaynak       │
                        └──────────────┘   └──────────────┘
                          ~150 kayıt         ~2000 kayıt
                          elle küratörlü     USDA + TürKomp

   ═══ BAĞIMSIZ ═══════════════════════════════════════════════════
      ┌──────────────┐        ┌────────────────────────┐
      │ kanit_chunk  │        │ langgraph_checkpoint   │
      │ (§6.4)       │        │ (ayrı şema)            │
      └──────────────┘        └────────────────────────┘
```

### 7.2 İndeks planı

```
 TABLO        │ İNDEKS                          │ NEDEN
──────────────┼─────────────────────────────────┼─────────────────────
 kanit_chunk  │ HNSW (embedding vector_cosine)  │ semantik arama
 kanit_chunk  │ GIN (tsv)                       │ BM25
 kanit_chunk  │ BTREE (konu)                    │ ön filtre
 besin        │ GIN (ad_tr gin_trgm_ops)        │ Türkçe fuzzy eşleşme
 egzersiz     │ BTREE (birincil_kas, ekipman)   │ program üretim filtresi
 antrenman_log│ BTREE (kullanici_id, tarih)     │ haftalık toplama
 ogun_log     │ BTREE (kullanici_id, tarih)     │ haftalık toplama
 program      │ PARTIAL (kullanici_id) WHERE    │ aktif program tek sorgu
              │   aktif = true                  │
```

### 7.3 KVKK katmanı

```
 ┌──────────────────────────────────────────────────────────────┐
 │  🔒 ŞİFRELİ KOLONLAR (uygulama katmanı, AES-256)             │
 │     profil.ilaclar[] · profil.hastaliklar[] · profil.kisitlar│
 │     → DB dump'ı sızsa bile sağlık verisi okunamaz            │
 ├──────────────────────────────────────────────────────────────┤
 │  📝 AÇIK RIZA: kayıt anında, sürüm numaralı, tarihli         │
 ├──────────────────────────────────────────────────────────────┤
 │  🗑️ SİLME: hesap silme → soft delete → 30 gün → purge cron   │
 ├──────────────────────────────────────────────────────────────┤
 │  🚫 LOG: ham profil verisi uygulama log'una YAZILMAZ         │
 │     telemetri sadece kullanici_id + süre + token sayısı      │
 ├──────────────────────────────────────────────────────────────┤
 │  🌍 DIŞARI: LLM'e giden payload'da isim/eposta yok;          │
 │     profil anonim sayıya indirgenir (yaş, kilo, hedef)       │
 │     🔒 ilaclar/hastaliklar LLM'e HİÇ gönderilmez —           │
 │        guardrail'a (saf Python) girer, prompt'a girmez       │
 └──────────────────────────────────────────────────────────────┘
```

---

## §8 — API YÜZEYİ + SSE

```
 METOD │ YOL                    │ GİRDİ           │ ÇIKTI        │ AUTH
───────┼────────────────────────┼─────────────────┼──────────────┼──────
 POST  │ /v1/auth/kayit         │ eposta, parola  │ JWT          │  –
 POST  │ /v1/auth/giris         │ eposta, parola  │ JWT          │  –
 POST  │ /v1/profil             │ Profil          │ 201          │ ✅
 POST  │ /v1/sohbet             │ mesaj           │ 🔴 SSE       │ ✅
 GET   │ /v1/program/aktif      │ –               │ Program      │ ✅
 POST  │ /v1/log/antrenman      │ set kaydı       │ 201          │ ✅
 POST  │ /v1/log/ogun           │ öğün kaydı      │ 201          │ ✅
 GET   │ /v1/rapor/haftalik     │ hafta_no?       │ Rapor        │ ✅
 GET   │ /health, /ready        │ –               │ ok           │  –
                                                    ↑ rate limit dışı
```

### SSE olay tipleri

```
 event: durum      data: {"asama":"kanıt aranıyor"}    ← UI'da spinner metni
 event: token      data: {"metin":"Haftada "}          ← kelime kelime akış
 event: kaynak     data: {"kunye":"...","doi":"...",   ← künye kartı
                          "rozet":"meta_analiz",
                          "tartismali":true}
 event: program    data: {Program JSON}                ← yapılandırılmış çıktı
 event: uyari      data: {"kod":"K7","metin":"..."}    ← guardrail uyarısı
 event: onay       data: {"tip":"program_onay",        ← 🙋 HITL: graf DURDU
                          "secenekler":[...]}             UI buton gösterir
 event: bitti      data: {"sure_ms":4210,
                          "cache_isabet":true}
```

**HITL devam endpoint'i** — `interrupt()` sonrası kullanıcı kararını geri gönderir:

```
 POST /v1/sohbet/devam
 {"thread_id": "...", "secim": "onayla"}          → graf kaldığı yerden sürer
 {"thread_id": "...", "secim": "hareket_degistir",
  "set_id": 42, "yeni_egzersiz_id": 17}           → LLM'siz swap
```

> `thread_id` LangGraph checkpointer anahtarıdır. Kullanıcı uygulamayı kapatıp 2 gün sonra dönse bile bekleyen onay ekranından devam eder.

### İstek yaşam döngüsü

```
 📱mobil      🌐FastAPI     🤖LangGraph      🔧Tools      🗄️Postgres    🌍LLM API
   │             │              │              │              │            │
   │POST /sohbet │              │              │              │            │
   ├────────────►│              │              │              │            │
   │             │  FitState    │              │              │            │
   │             ├─────────────►│              │              │            │
   │             │              │ profil_yukle │              │            │
   │             │              ├─────────────────────────────►│           │
   │             │              │◄─────────────────────────────┤           │
   │◄ durum ─────┤◄─────────────┤ router                                   │
   │             │              ├──────────────────────────────────────────►│
   │             │              │◄──────────────────────────────────────────┤
   │             │              │ program_uret (ReAct)                      │
   │             │              ├─────────────►│ hesapla_tdee │            │
   │             │              │              ├─ara_egzersiz►│            │
   │◄ token ─────┤◄─────────────┤              ├─ara_kanit───►│            │
   │◄ token ─────┤              │◄─────────────┤              │            │
   │             │              │ ╔══guardrail══╗ 🐍 saf python           │
   │             │              │ ╚═════════════╝                          │
   │             │              │ kaydet_program (TX)─────────►│           │
   │◄ kaynak ────┤              │              │              │            │
   │◄ program ───┤              │              │              │            │
   │◄ bitti ─────┤◄─────────────┤              │              │            │
```

---

## §9 — MOBİL MİMARİ

```
 ┌────────────────────────────────────────────────────────────────┐
 │  app/                                                          │
 │  ├── onboarding/          ← profil tamamlanana kadar KİLİT     │
 │  │   ├── 1-temel.tsx        yaş, cinsiyet, boy, kilo           │
 │  │   ├── 2-hedef.tsx        hedef, gün sayısı, deneyim         │
 │  │   ├── 3-ekipman.tsx      ekipman erişimi                    │
 │  │   └── 4-saglik.tsx       🔒 ilaç, hastalık, kısıt, RIZA     │
 │  └── (tabs)/                                                   │
 │      ├── sohbet.tsx      💬 SSE · künye kartı · rozet · 🔄     │
 │      │                      🔘 hızlı eylem chip'leri           │
 │      │                      🙋 onay kartı (interrupt gelince)  │
 │      ├── program.tsx     🏋️ bugünün antrenmanı · 🔢 set sayacı │
 │      │                      ⏱️ dinlenme · 📋 uzun bas→alternatif│
 │      ├── beslenme.tsx    🍽️ makro halkası · 🔍 besin ara+tıkla │
 │      │                      (NL girişi sadece fallback)        │
 │      └── ilerleme.tsx    📈 haftalık rapor · hacim/kilo grafik │
 └────────────────────────────────────────────────────────────────┘
```

### 9.1 Hızlı eylem chip'leri — router'ı atlar

```
 ┌──────────────────────────────────────────────────────────┐
 │ 💬 Sohbet ekranı, mesaj kutusunun üstünde:               │
 │                                                          │
 │  [🏋️ Program yaz] [🍽️ Öğün ekle] [📊 Haftamı değerlendir]│
 │                                                          │
 │  → chip'e basınca niyet DOĞRUDAN gönderilir:             │
 │     POST /v1/sohbet {"niyet":"program_uret", "mesaj":""} │
 │  → router LLM çağrısı ATLANIR (~200 token × her istek)   │
 └──────────────────────────────────────────────────────────┘
```

### 9.2 Onay kartı (HITL) — SSE `event: onay` gelince

```
 ┌────────────────────────────────────────────────────────┐
 │  📋 Bu haftanın programı hazır                         │
 │  ────────────────────────────────────────────────────  │
 │  Pzt · İtme      Bench 4×6-8 · Incline DB 3×8-10 ...   │
 │  Çar · Çekme     Barbell Row 4×6-8 · Lat Pull 3×10 ... │
 │  Cum · Bacak     Squat 4×5-7 · RDL 3×8-10 ...          │
 │  ────────────────────────────────────────────────────  │
 │  🎯 2650 kcal · 180P / 280K / 75Y                      │
 │  📚 Schoenfeld 2017 🟢  ·  Helms 2018 🟣               │
 │  ────────────────────────────────────────────────────  │
 │  [ ✅ Onayla ]  [ 🔄 Hareket değiştir ]  [ ✏️ Baştan ]  │
 └────────────────────────────────────────────────────────┘
       │              │                      │
       ▼              ▼                      ▼
   kaydet      LLM'siz swap          program_uret'e dön
   (0 token)   (0 token)             (yeni kısıtla)
```

### Ekran ↔ endpoint eşlemesi

```
 EKRAN      │ OKUR                    │ YAZAR
────────────┼─────────────────────────┼──────────────────────────
 onboarding │ –                       │ POST /v1/profil
 sohbet     │ POST /v1/sohbet (SSE)   │ (agent yazar)
 program    │ GET /v1/program/aktif   │ POST /v1/log/antrenman
 beslenme   │ GET /v1/program/aktif   │ POST /v1/log/ogun
 ilerleme   │ GET /v1/rapor/haftalik  │ –
```

### State stratejisi

```
 ┌──────────────────────────────────────────────────────────┐
 │ Sunucu durumu  → TanStack Query  (cache · retry · stale) │
 │ SSE akışı      → react-native-sse → local component state│
 │ Oturum (JWT)   → expo-secure-store                       │
 │ Global store   → ❌ YOK. İhtiyaç doğunca Zustand eklenir. │
 └──────────────────────────────────────────────────────────┘
```

---

## §10 — DAĞITIM TOPOLOJİSİ

```
┌─────────────────┐              ┌────────────────────────────────────┐
│   📱 telefon    │              │     🖥️ sunucu (VPS veya lokal)     │
│                 │              │  ┌──────────────────────────────┐  │
│   Expo app      │   HTTPS      │  │  docker compose              │  │
│                 │◄────────────►│  │                              │  │
│  ┌───────────┐  │   JWT · SSE  │  │  ┌──────────┐  ┌───────────┐ │  │
│  │TanStack Q │  │              │  │  │ fastapi  │──│postgres16 │ │  │
│  │  cache    │  │              │  │  │ uvicorn  │  │ pgvector  │ │  │
│  └───────────┘  │              │  │  │          │  │ pg_trgm   │ │  │
│  ┌───────────┐  │              │  │  └────┬─────┘  └───────────┘ │  │
│  │secure-stor│  │              │  │       │         volume: pgdata│  │
│  └───────────┘  │              │  └───────┼──────────────────────┘  │
└─────────────────┘              └──────────┼─────────────────────────┘
                                            │ HTTPS
                                            │ (tek dış bağımlılık)
                                            ▼
                              ┌──────────────────────────────┐
                              │  🌍 LLM API                   │
                              │     GPT-5.4 nano + embedding  │
                              │     ⚠️ kesinti → retrieval ve │
                              │        hesap çalışmaya devam  │
                              │        eder, üretim durur     │
                              │     💰 ~$27-44/ay @1000 kull. │
                              └──────────────────────────────┘
```

**Maliyet dağılımı:** Postgres kendi makinende/VPS'te → veri sende, KVKK kolay, depolama maliyeti yok. Dışarı çıkan tek değişken maliyet LLM (§2.2). Cache yok — in-memory (§2.3).

**Degradasyon davranışı:**

```
 KESİNTİ                │ ÇALIŞMAYA DEVAM EDEN         │ DURAN
────────────────────────┼──────────────────────────────┼──────────────
 LLM API erişilemiyor   │ program görüntüleme · log    │ program üretimi
                        │ kaydı · haftalık rapor ·     │ soru-cevap
                        │ hareket değiştirme · besin   │ revizyon
                        │ arama  (§5.8 hızlı yol!)     │
 Postgres erişilemiyor  │ (hiçbiri)                    │ tümü
```

> §5.8'in hızlı yolu burada ikinci kez kazandırıyor: LLM çökse bile uygulamanın günlük kullanım yüzeyi ayakta kalır.

---

## §11 — KLASÖR YAPISI (tüm repo)

> Backend katman ağacının detayı §3.4'te. Burası mobil dahil tam repo görünümü.

```
fitbuddy/
├── docker-compose.yml            postgres + backend
├── README.md
│
├── backend/
│   ├── Dockerfile   requirements.txt   alembic.ini   pytest.ini
│   ├── app/
│   │   ├── main.py
│   │   ├── api/v1/       auth.py profil.py sohbet.py log.py rapor.py
│   │   ├── agent/        graf.py durum.py araclar.py promptlar.py
│   │   │   └── dugumler/ router.py program_uret.py log_kaydet.py
│   │   │                 soru_yanitla.py revizyon.py sohbet.py
│   │   │                 onay.py guardrail_dugum.py
│   │   ├── domain/       hesap.py guardrail.py kurallar.py tipler.py
│   │   │                 🔒 0 BAĞIMLILIK
│   │   ├── db/           models.py repo.py session.py kripto.py
│   │   ├── rag/          ingest.py retriever.py
│   │   ├── llm.py        ⚠️ TEK model bağımlılık noktası
│   │   ├── cache.py      TTLCache · §2.3
│   │   ├── core/         config.py
│   │   └── schemas/      program.py profil.py log.py
│   ├── seed/             besin.py  egzersiz.py
│   ├── eval/             altin_sorular.yaml  guardrail_vakalari.yaml
│   ├── tests/            test_hesap.py test_guardrail.py test_graf.py
│   │                     test_retriever.py test_api.py sahte.py
│   └── migrations/       alembic versions/
│
└── mobile/
    ├── app.json          ad · ikon · plugins · extra.apiUrl
    ├── package.json
    ├── app/
    │   ├── _layout.tsx           QueryClient + profil kapısı
    │   ├── giris.tsx
    │   ├── onboarding/           _layout · 1-temel · 2-hedef
    │   │                         3-ekipman · 4-saglik 🔒
    │   └── (tabs)/               _layout · sohbet · program
    │                             beslenme · ilerleme
    ├── components/       KunyeKarti.tsx  OnayKarti.tsx
    │                     MakroHalkasi.tsx  SetSatiri.tsx
    └── lib/              api.ts  sse.ts  auth.ts
```

> Kurulum, routing kuralları ve SSE tuzakları: **`expo_manual.md`**

---

## §12 — YAPIM SIRASI

```
 FAZ 0 ──► FAZ 1 ──┬─► FAZ 2 ──┬─► FAZ 4 ──► FAZ 5 ──► FAZ 6
                   └─► FAZ 3 ──┘
                   (paralel gidebilir)
```

```
 FAZ │ İŞ                              │ ✅ VERIFY
─────┼─────────────────────────────────┼──────────────────────────────────
  0  │ repo · docker compose           │ /health 200 döner
     │ (postgres+pgvector) · FastAPI   │ Expo uygulaması telefonda açılır
     │ iskelet · Expo iskelet          │
─────┼─────────────────────────────────┼──────────────────────────────────
  1  │ referans veri seed              │ ara_besin("tavuk göğsü",200)
     │ besin (~2000) · egzersiz (~150) │   → doğrulanmış makro
     │                                 │ ara_egzersiz(göğüs,[dumbbell])
     │                                 │   → boş değil
─────┼─────────────────────────────────┼──────────────────────────────────
  2  │ domain/hesap.py                 │ pytest: bilinen profil→beklenen
     │ domain/guardrail.py             │   TDEE (±%2)
     │                                 │ 15 guardrail vakası %100 geçer
─────┼─────────────────────────────────┼──────────────────────────────────
  3  │ RAG: korpus · ingest ·          │ 20 altın soru → her yanıtta künye
     │ hibrit arama                    │   + DOI + rozet
     │                                 │ ingest.py yazar dağılım raporu
     │                                 │   basar, %40 eşiğinde DURUR
─────┼─────────────────────────────────┼──────────────────────────────────
  4  │ LangGraph: router +             │ profil → şemaya uyan Program JSON
     │ program_uret + guardrail +      │ guardrail ihlali üretimi DURDURUR
     │ 🙋 onay kapısı (interrupt)      │   (1000 kcal talebi reddedilir)
     │ + TTLCache                      │ onay verilmeden DB'ye YAZILMIYOR
     │                                 │ aynı soru 2. kez → cache isabeti
─────┼─────────────────────────────────┼──────────────────────────────────
  5  │ log düğümleri +                 │ 1 haftalık sahte log → revize
     │ haftalik_revizyon grafiği +     │   programın hacmi ÖLÇÜLEBİLİR
     │ 🙋 revizyon onayı               │   şekilde değişiyor
     │                                 │ onaylanmadan eski program aktif
─────┼─────────────────────────────────┼──────────────────────────────────
  6  │ Expo UI + SSE bağlama           │ telefonda uçtan uca:
     │                                 │ onboarding→program→log→rapor
     │                                 │ LLM'i kapat → hızlı yol hâlâ
     │                                 │   çalışıyor (§10 degradasyon)
```

### ⚡ Faz 2.5 — hızlı yol UI (opsiyonel ama önerilen)

```
 Faz 2 bittiğinde elinde ZATEN çalışan bir uygulama var:
 ┌────────────────────────────────────────────────────────────┐
 │  form ile profil  →  hesapla_makro  →  makro hedefi göster │
 │  besin ara + tıkla →  günlük makro takibi                  │
 │  egzersiz ara     →  elle program kur → set logla          │
 │                                                            │
 │  🤖 LLM: 0 çağrı        💰 maliyet: $0                     │
 └────────────────────────────────────────────────────────────┘

 Bu, Faz 4'ten ÖNCE test kullanıcısına verilebilir. Agent bunun
 üstüne "otomatik program yazan" katman olarak gelir — sıfırdan
 bir ürün değil, var olan ürünün hızlandırıcısı.
```

> **Neden önemli:** Agent'a bağımlı olmayan bir omurga, LLM sağlayıcısı/modeli değişse de ürünü ayakta tutar. §5.8'in doğal sonucu.

### Eval kapıları (CI)

```
 ┌─────────────────────────────────────────────────────────────┐
 │ prompt veya model değişti                                   │
 │              ▼                                              │
 │ ┌─────────────────────────┬────────────────────────────┐    │
 │ │ altın soru seti (30)    │ künye + rozet var mı?      │    │
 │ │ guardrail vakaları (15) │ HEPSİ reddedilmeli  ⛔100% │    │
 │ │ korpus tarafsızlık      │ max yazar_grubu ≤ %40      │    │
 │ │ program şema testi      │ Pydantic geçer, hacim      │    │
 │ │                         │ hedef aralığında           │    │
 │ └─────────────────────────┴────────────────────────────┘    │
 │              ▼                                              │
 │      geçmezse → ⛔ DEPLOY BLOKE                             │
 └─────────────────────────────────────────────────────────────┘
```

---

## §13 — KAPSAM DIŞI (ve nedenleri)

```
 ÇIKARILDI                        │ NEDEN
──────────────────────────────────┼───────────────────────────────────────
 Kas haritası / renk kodlu        │ görsel-veri projesi, agentic RAG ile
   aktivasyon                     │ ilgisi yok → ayrı spec
 Rehabilitasyon & ağrı motoru     │ yüksek yasal risk, klinik doğrulama
                                  │ gerektirir → ayrı spec
 Takviye katalogu                 │ statik içerik, agent'a bir şey öğretmiyor
 İlaç–takviye etkileşim motoru    │ yarım yapılırsa TEHLİKELİ; MVP takviye
                                  │ önermiyor → beyan bayrağı yeter (K7)
 "Empatik sohbet" ayrı modülü     │ motor değil → sohbet düğümü ton talimatı
 3D/GIF animasyon                 │ içerik üretim projesi
 Foto postür analizi · sesli koçluk│ PMF kanıtlanmadan yatırım
 Sci-Hub pipeline                 │ TELİF İHLALİ
 Ektomorf/mezomorf/endomorf       │ somatotip bazlı programlamanın kanıt
                                  │ desteği yok — kanıta dayalı ürüne aykırı
 "Q-açısına göre egzersiz açısı"  │ uydurma spesifiklik; cinsiyet zaten
                                  │ BMR hesabına giriyor
 Çapraz sinerji motoru            │ "%8 güç artışı" gibi uydurma kesinlik
```

---

## §14 — RİSK KAYDI

```
 RİSK                          │ ETKİ │ AZALTMA
───────────────────────────────┼──────┼──────────────────────────────────
 LLM maliyeti beklenenin       │ 🟠   │ §5.8 hızlı yol (etkileşimlerin
   üstüne çıkar                │      │ %80'i LLM'siz) · prompt cache
                               │      │ ön eki sabit · kullanıcı başı
                               │      │ rate limit · Faz 4'te gerçek
                               │      │ token telemetrisi
 LLM sağlayıcı kesintisi       │ 🟠   │ hızlı yol ayakta kalır (§10) ·
                               │      │ model bağımlılığı llm.py'de izole
 Cache tek worker varsayımı    │ 🟡   │ 2. worker eklendiği gün Redis;
   kırılır                     │      │ çağrı arayüzü değişmiyor (§2.3)
 Türkçe besin adı eşleşmemesi  │ 🟠   │ TürKomp öncelik · pg_trgm fuzzy ·
                               │      │ "bunu mu demek istedin?" onayı
 ReAct döngüsü 8 turda bitmez  │ 🟠   │ tur limiti + guardrail'a
                               │      │ "üretilemedi" ile düşer
 LangGraph checkpoint şema     │ 🟡   │ ayrı Postgres şeması
   çakışması                   │      │
 Sağlık verisi sızıntısı       │ 🔴   │ AES-256 kolon · JWT izolasyon ·
                               │      │ log'da ham profil yok · LLM'e
                               │      │ anonim payload
 Program kalitesi ölçülemez    │ 🟠   │ altın set + şema testi tek objektif
                               │      │ ölçüt; kullanıcı geri bildirimi
                               │      │ Faz 6 sonrası
 Korpus tek ekole kayar        │ 🟡   │ %40 yazar_grubu kapısı (ingest'te
                               │      │ hata fırlatır)
```

---

```
╔══════════════════════════════════════════════════════════════════════╗
║  MVP TAMAM SAYILIR:                                                  ║
║  kayıt → profil → kanıtlı program → 🙋 onay → 1 hafta log →          ║
║  revize program → 🙋 onay                                            ║
║  Bunun ötesindeki her şey bir SONRAKİ spec'in konusudur.             ║
╚══════════════════════════════════════════════════════════════════════╝

           ÜÇ TAŞIYICI KARAR — hepsi aynı yöne bakıyor
 ┌────────────────────────────────────────────────────────────────────┐
 │ 1️⃣  Sayı LLM'den gelmez     → SQL tablosu + saf Python (§4)        │
 │ 2️⃣  Güvenlik LLM'e sorulmaz → deterministik guardrail geçidi (§5.6)│
 │ 3️⃣  Parmakla verilebilen    → form/buton/liste, LLM yok (§5.8)     │
 │     girdi satın alınmaz                                            │
 │                                                                    │
 │  Sonuç: LLM sadece GERÇEKTEN dil işi olan yerde çalışır.           │
 │  Ucuz kalır, yanılma yüzeyi küçülür, sağlayıcı değişse ürün durur. │
 └────────────────────────────────────────────────────────────────────┘
```

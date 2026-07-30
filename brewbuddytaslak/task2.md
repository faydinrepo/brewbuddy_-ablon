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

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

# BrewBuddy — akıllı kahve makinesi destek asistanı (intern eğitim projesi)

Bu **kurgu** bir projedir. ORKIKS'in **OSP** ürün-destek asistanının küçük ikizi:
tek ürün (BrewBuddy X1) için RAG destek asistanı — kılavuz, sipariş ve garanti
sorularını **tek bilgi tabanından** cevaplar. Gerçek ORKIKS koduna/verisine
**dokunmaz** — tamamen bağımsız çalışır.

Amaç: LangChain'de RAG akışını uçtan uca **tek LCEL chain** olarak kurmak.
Agent/tool yok — sade tutulur. Her parça tek başına verify edilebilir. Tamamı
**lokalde, tek PC'de** çalışır — dış servis yok, sadece Gemini API çağrısı.

## Kilitli stack (değiştirme)

| Katman | Seçim |
|--------|-------|
| LLM | **Gemini 2.5 Flash** (`gemini-2.5-flash`) |
| Framework | **LangChain** (tek LCEL chain, agent yok) |
| Vector DB | **FAISS** (in-memory, `faiss-cpu`) |
| Bilgi tabanı | **Markdown** (`data/*.md`) — ayrı DB yok |

## Kurulum

```powershell
cd brewbuddy
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # Ferhat'ın verdiği geçici key'i .env'e yapıştır
```

## Çalıştırma Akışı

Projeyi sıfırdan çalıştırmak veya verileri güncellemek için sırasıyla aşağıdaki adımları izleyin:

1. **Veri Toplama (Scraping):** Sitedeki ve kılavuzdaki en güncel verileri çeker.
   ```powershell
   python scrape.py
   ```
2. **Vektör İndeksleme (Ingestion):** Çekilen verileri böler, embed eder ve kalıcı FAISS indeksini oluşturur.
   ```powershell
   python ingest.py
   ```
3. **API Sunucusunu Başlatma (Serve):** Sorgulama servisini ayağa kaldırır.
   ```powershell
   uvicorn app.main:app --reload
   ```


## Veri (kurgu — istersen genişlet)

Bilgi tabanının tamamı `data/*.md` — hepsi tek RAG chain'e girer:
- `data/brewbuddy_manual.md` — kullanım kılavuzu, hata kodları, SSS
- `data/siparisler.md` — sipariş kayıtları + kargo/iade politikası
- `data/garanti.md` — garanti kayıtları + kapsam
- `config.py` — kilitli model adları + `.env` yükleme (buradan import et)

## Öğrenme + görevler

- **`LEARN.md`** — önce bunu oku: API key, LangChain, embedding, vector search,
  RAG, FastAPI kavramları kısaca.
- **`docs/tasks/task1.md`** — ödev 1: işi task task böler (T0→T3), her birinde
  öğrenilecek kavram + alt adımlar + kabul kriteri. Sırayla ilerle, verify etmeden geçme.
- **`docs/tasks/task2.md`** — ödev 2: konuşma hafızası + session (T4→T6). Ödev 1 bitince.
- **`docs/tasks/task3.md`** — ödev 3: vector DB derinleşmesi (şimdilik kavram taslağı).

Özet akış:
1. **T1** RAG chain (`rag.py`) — `data/*.md` bilgi tabanından tek LCEL chain ile cevap
2. **T2** CLI (`cli.py`) — terminalden sohbet
3. **T3** FastAPI (`api.py`) — `/chat` endpoint ile dışarı aç

## Sürüm kontrolü — ZORUNLU

Bu projeyi **git ile** yürüteceksin. Amaç sadece kod değil, sürüm kontrolü
alışkanlığı kazanmak.

- İlk gün: `git init` (ya da bu klasörü GitHub'a **private** repo yap).
- **Her görev bittiğinde bir commit** at — anlamlı mesajla:
  `git commit -m "T1: RAG zinciri çalışıyor"`.
- `.env` commit'lenmez (`.gitignore` zaten koruyor — kontrol et).
- Sonunda ben commit geçmişine bakacağım; T0→T3 adım adım görünmeli.

**Terminal zor geliyorsa:** komut ezberlemene gerek yok — **GitHub Desktop**
(GUI) kur (https://desktop.github.com). "Commit", "Push", geçmiş görüntüleme
hepsi tıkla-geç. Önce onunla başla, git komutlarını sonra öğrenirsin.

## Kurallar

- Ayrı `.venv`, ayrı `requirements.txt` — ORKIKS backend'ine dokunma.
- Her parçayı bitirince verify komutunu çalıştır, sonuç ekran görüntüsü/çıktı sakla.
- Kod okunur olsun; fonksiyon adları fiil olsun (`build_...`, `answer`).
- LangChain'e bağlı kal — agent/tool ekleme, tek chain yeter.
- Takıldığın yerde varsayımını söyle, sessizce rastgele seçme.

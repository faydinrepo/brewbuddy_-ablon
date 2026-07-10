# Öğrenilecek Kavramlar (görevlere başlamadan önce oku)

Bu dosya **kavramları** anlatır, `docs/tasks/task1.md` ise **ne yapacağını** adım adım söyler.
Hiçbir şey bilmiyormuş gibi yazıldı — panik yok. Önce buradaki bölümü kısaca oku,
sonra ilgili görevde uygulayınca oturur. Anlamadığın terimi en alttaki
**Mini Sözlük**'te ara.

Akıl formülü: **soru → en yakın metni bul → o metni LLM'e ver → LLM cevap yazsın.**
Bütün proje bu tek cümleyi kodlamaktan ibaret.

---

## 0. Terminal nedir, nasıl açılır
- **Terminal** = bilgisayara komut yazdığın siyah pencere. Fare yerine yazıyla iş yaparsın.
- Windows'ta biz **PowerShell** kullanacağız. Açmak için: Başlat → "PowerShell" yaz → Enter.
- Proje klasörüne gitmek için: `cd` (change directory) komutu.
  Örnek: `cd C:\Users\...\brewbuddy` yazıp Enter'a bas. Artık komutlar bu klasörde çalışır.
- Bir komut çalıştırınca ekrana **çıktı** (sonuç ya da hata) yazılır. Hata olursa
  panik yapma — hata mesajını **olduğu gibi kopyala**, sonra bana sor.

## 1. Python ortamı: venv + pip
- **Python** = kod yazdığımız dil. `.py` uzantılı dosyalar Python dosyasıdır.
- **pip** = Python için "uygulama mağazası". `pip install X` dersen X kütüphanesini indirir.
- **Kütüphane (library)** = başkasının yazıp paylaştığı hazır kod. LangChain, FastAPI
  hepsi kütüphane. Sıfırdan yazmayız, `pip` ile kurarız.
- **venv (sanal ortam)** = bu projeye özel, izole bir Python kutusu. Neden?
  Her projenin kütüphaneleri birbirine karışmasın diye. `.venv` klasörü bu kutudur.
  - Kur: `py -3.13 -m venv .venv`
  - Aç (aktive et): `.venv\Scripts\Activate.ps1` → satır başında `(.venv)` görürsün.
  - Kütüphaneleri kur: `pip install -r requirements.txt` (listedeki her şeyi indirir).
- **Kural:** her yeni terminal açtığında önce venv'i aktive et, yoksa kütüphaneleri bulamaz.

## 2. LLM API + API key
- **LLM** (Large Language Model) = Gemini gibi "yaz-cevapla" yapan yapay zekâ. Senin
  bilgisayarında değil, Google'ın sunucusunda. Sen internetten "prompt gönder → cevap al".
- **Prompt** = LLM'e yazdığın metin/soru. **Cevap (completion)** = onun döndürdüğü metin.
- **API key** = o servise giriş anahtarın (kimlik + fatura). Şifre gibi gizlidir.
- Key `.env` adlı dosyada durur. `python-dotenv` kütüphanesi onu okuyup programa verir,
  LangChain otomatik alır. → `config.py`'a bak, orada hazır.
- **Kural:** key'i asla koda yazma, asla git'e commit'leme (`.gitignore`'da `.env` var).

## 3. LangChain + LCEL chain
- **LangChain** = LLM'le çalışırken tekrar eden işleri (prompt hazırla, model çağır,
  cevabı temizle, metin ara) hazır veren kütüphane. Biz **sadece bunu** kullanacağız.
- **LCEL** (LangChain Expression Language) = parçaları `|` işaretiyle bağlama biçimi.
  `retriever | prompt | model | parser` yazarsın; veri soldan sağa akar.
- Bu bağlanmış zincire **chain** denir. Bizim projede **tek bir chain** var — düz bir
  boru hattı. **Agent yok** (agent = karar verip döngü kuran karmaşık yapı; bize gerekmez,
  sade tutuyoruz). LangChain dışına çıkma.

## 4. Embedding nedir
- **Embedding** = metni **sayı listesine** (vektör) çevirmek. "kireç temizliği" →
  `[0.12, -0.7, ...]` (örn. 768 sayı). Bilgisayar metni değil, sayıyı karşılaştırabilir.
- Anlamca **yakın** metinler → sayı uzayında **yakın** noktalar olur. "kireç" ile
  "kalker" yakın çıkar; "kireç" ile "bitcoin" uzak.
- Bu çevirmeyi Gemini'nin embedding modeli yapar (`config.EMBED_MODEL`).

## 5. Vector DB + vector search + RAG
- **Vector DB (FAISS)** = embedding'leri (sayı listelerini) saklayan ve "şu soruya en
  yakın N metni getir" diye hızlı arama yapan yapı. Bizde bellekte (in-memory) durur.
- **Vector search** = sorunun embedding'ini çıkar → DB'de en yakın metin parçalarını bul.
  Anahtar kelime değil, **anlam** eşleşmesi. "makine ısındı" yazınca "aşırı ısınma E03"
  parçasını bulur, aynı kelime geçmese bile.
- **RAG** (Retrieval-Augmented Generation) = bulunan metni prompt'a koyup LLM'e
  "**sadece bunu kullan**, uydurma" demek. Böylece LLM kaynağa dayalı, doğru cevap verir.
  Bilgi bağlamda yoksa "bu bilgi elimde yok" der.

## 6. Tek bilgi tabanı (her şey aynı RAG'e girer)
- Kullanım kılavuzu, sipariş kayıtları, garanti kayıtları — hepsi `data/` içinde
  `.md` (markdown, düz metin) dosyası. Ayrı veritabanı **yok**.
- Üçü de aynı FAISS index'ine girer. Tek chain "E01 nedir?", "A123 nerede?",
  "SN-1002 garantim geçerli mi?" sorularının hepsini aynı yerden cevaplar.
- Yeni bilgi eklemek = ilgili `.md` dosyasına satır yazmak. Kod değişmez.

## 7. FastAPI (son adım)
- **API** = bir programın dışarıya açtığı "kapı"; başka programlar bu kapıdan
  istek gönderip cevap alır. **HTTP** = bu isteklerin konuştuğu dil.
- **FastAPI** = Python'da bu kapıyı açmanın kolay yolu. Bir fonksiyonun üstüne
  `@app.post("/chat")` yazınca o fonksiyon bir **endpoint** (adres) olur.
- Biz tek endpoint yapacağız: `POST /chat`. Kullanıcı `{"soru": "..."}` gönderir,
  sen `rag.answer(soru)` çağırıp cevabı geri yollarsın.
- Çalıştırınca tarayıcıda `http://127.0.0.1:8000/docs` açılır — orada butonla test edersin.

## 8. Git / sürüm kontrolü (ZORUNLU)
- **Git** = kodun her halini kaydeden zaman makinesi. **Commit** = o anki durumun
  fotoğrafı. Bozarsan eski commit'e geri dönersin.
- **Neden:** ne zaman ne değişti görünür, geri alabilirsin, ekip çakışmadan çalışır.
  Profesyonel her projede vardır — alışkanlık kazanman lazım.
- **Temel akış:** değişiklik yap → `git add .` → `git commit -m "ne yaptın"`.
- **Bu projede kural:** her görev (T0…T3) bitince bir commit at, mesajı anlamlı olsun.
- **Terminal zor geliyorsa:** **GitHub Desktop** (GUI) kur — commit/geçmiş hepsi
  tıkla-geç. Komutları sonra öğrenirsin, önce alışkanlığı kazan.

---
Özet akış: **key ile Gemini'ye bağlan → tüm `data/*.md`'yi embed et → FAISS'e koy →
soru gelince en yakın metni bul (RAG) → tek LCEL chain cevap yazsın → FastAPI `/chat`
ile dışarı aç.**

## Mini Sözlük (takılınca buraya bak)
- **terminal / PowerShell** — komut yazdığın pencere.
- **venv** — projeye özel izole Python kutusu (`.venv` klasörü).
- **pip** — kütüphane kuran araç (`pip install`).
- **kütüphane** — hazır, paylaşılmış kod (LangChain, FastAPI...).
- **API key** — servise gizli giriş anahtarı; `.env`'de durur.
- **prompt** — LLM'e yazdığın metin. **completion** — onun cevabı.
- **LLM** — Gemini gibi yaz-cevapla yapay zekâ.
- **embedding** — metni sayı listesine çevirme.
- **vektör** — sayı listesi (embedding'in çıktısı).
- **FAISS** — embedding'leri saklayıp arayan vector DB.
- **retriever** — "soruya en yakın metni getir" işini yapan parça.
- **RAG** — bulunan metni LLM'e verip ona dayalı cevap ürettirmek.
- **chain** — `|` ile bağlanmış işlem hattı (LCEL).
- **endpoint** — API'nin bir adresi (örn. `/chat`).
- **commit** — kodun o anki kaydı (git fotoğrafı).

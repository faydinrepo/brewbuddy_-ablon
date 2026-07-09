# BrewBuddy — Ödev 3: Vector DB & Retrieval Derinleşmesi (KAVRAM taslağı)

> Bu dosya **henüz tam görev değil** — sadece **konu/kavram haritası.** Ödev 2 (session)
> bitip verify geçince buradaki başlıklardan tam görevler (T7, T8, … Öğren/Adımlar/Kabul
> formatında) yazılacak. Şimdilik amaç: neyi öğreneceğini görmen ve önden okuman.

Ödev 1'de vector DB'yi **en basit** haliyle kullandık: `data/*.md` → chunk → embed →
FAISS (bellek içi). Ödev 3'te **tek yeni eksen bu**: retrieval'ı ciddiye almak.
Session'a (ödev 2) dokunmayacağız.

---

## Kavramlar (öğrenilecek başlıklar)

**1. Persistent FAISS (kalıcı index)**
Şu an her açılışta baştan embed'leniyor (paralı + yavaş). Index'i **diske kaydet/oku**,
sadece yoksa kur. *Not:* klasör adında `ş` var → FAISS'in C okuyucusu non-ASCII path
sevmez; ASCII geçici klasör üzerinden kaydet/yükle. Öğren: I/O, `allow_dangerous_deserialization`, idempotency.

**2. Ingestion pipeline (veri değişince ne olur)**
`data/*.md` değişince index bayatlar. "Ne zaman yeniden indekslerim?" sorusu.
İndeksleme adımını `rag`'tan ayrı bir `ingest.py`'ye çıkarmak. Öğren: build vs serve ayrımı.

**3. Chunking stratejisi**
`chunk_size`/`overlap` kaliteyi doğrudan etkiler. Çok büyük → alakasız bağlam; çok küçük →
kopuk cümle. Öğren: token vs karakter, semantic/başlık-bazlı bölme.

**4. Metadata & filtreleme**
Her chunk'a kaynağını (`dosya: siparisler.md`) ekle; sipariş sorusunda **sadece**
siparişler'de ara. Öğren: `Document.metadata`, retriever `filter`.

**5. Retrieval kalitesi**
`top_k` kaç chunk çekilecek, **MMR** (çeşitlilik), **re-ranking** (çekileni yeniden sırala),
**hybrid** (keyword + vektör). Öğren: retriever ayarları, precision/recall dengesi.

**6. Kaynak gösterme (citations)**
Cevapla birlikte "hangi dosyadan geldi" döndür → güven + hata ayıklama. Öğren: retriever
çıktısındaki dokümanları cevaba iliştirme.

**7. Retrieval değerlendirmesi (eval)**
"Doğru cevap" değil, **doğru chunk geldi mi**? Küçük bir soru→beklenen-kaynak seti ile
otomatik ölçüm. Öğren: eval disiplini, regression yakalama (bugün model 404'ünü elle
yakaladık — otomatik olsaydı script yakalardı).

**8. Ölçek**
Çok/büyük doküman, çoklu koleksiyon, farklı vector store (Chroma/pgvector). Öğren:
FAISS ne zaman yetmez, gerçek vector DB ne getirir. *Not:* gerekmedikçe büyütme (YAGNI).

---

## Sıralama önerisi (ödev 2 bitince netleşecek)
Kolay → zor: **1 (persistent)** → **2 (ingest ayrımı)** → **4 (metadata filtre)** →
**6 (citations)** → **7 (retrieval eval)**. 3/5/8 ileri seviye, en son.

## Not
Her ödev **tek yeni kavram** öğretir (ödev 1 = RAG temeli, ödev 2 = session, ödev 3 = retrieval).
Aynı anda iki eksende karmaşıklaştırma — ders bulanır.

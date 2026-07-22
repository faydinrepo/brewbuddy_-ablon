from pathlib import Path
import datetime
from app.core.config import settings
from app.services.rag import safe_load_faiss, INDEX_DIR
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Arama algoritması seçimi: "similarity" veya "mmr"
RETRIEVER_TYPE = "similarity"

# Değerlendirme soru seti: (Soru, Beklenen Kaynak)
SORULAR = [
    ("E01 hatası ne demek?", "kilavuz"),
    ("Makinenin fiyatı ne kadar?", "urun"),
    ("Kullanıcılar süt köpürtücüden memnun mu?", "yorumlar"),
    ("Demleme grubunu nasıl yağlayabilirim?", "sss"),
    ("Espresso makinem açılmıyor ne yapmalıyım?", "sss"),
    ("LatteGo temizliği nasıl yapılır?", "kilavuz"),
    ("Cihazın su haznesi kapasitesi nedir?", "urun"),
    ("Kargo paketlemesi nasıldı?", "yorumlar")
]


def main():
    print(f"Retrieval kalitesi değerlendirmesi başlatılıyor (Arama Tipi: {RETRIEVER_TYPE})...")
    
    # Kalıcı indeksimizi yüklüyoruz
    try:
        embeddings = GoogleGenerativeAIEmbeddings(model=settings.embed_model)
        store = safe_load_faiss(INDEX_DIR, embeddings)
    except Exception as e:
        print(f"HATA: İndeks yüklenemedi: {e}")
        print("Lütfen önce 'python ingest.py' çalıştırın.")
        return
        
    k_degeri = 4
    hits = 0
    
    print("\n--- Sorular ve Arama Sonuçları ---")
    for soru, beklenen_kaynak in SORULAR:
        # Arama Tipi Seçimi (T13)
        if RETRIEVER_TYPE == "mmr":
            dönen_dokümanlar = store.max_marginal_relevance_search(soru, k=k_degeri, fetch_k=20)
        else:
            dönen_dokümanlar = store.similarity_search(soru, k=k_degeri)
            
        # Beklenen kaynağın dönen dokümanların metadata'larında olup olmadığını kontrol ediyoruz
        kaynaklar = [doc.metadata.get("kaynak") for doc in dönen_dokümanlar]
        
        hit = beklenen_kaynak in kaynaklar
        if hit:
            hits += 1
            durum = "BAŞARILI (HIT)"
        else:
            durum = "BAŞARISIZ (MISS)"
            
        print(f"Soru: {soru}")
        print(f"  -> Beklenen: {beklenen_kaynak} | Dönenler: {kaynaklar} | {durum}")
        
    toplam = len(SORULAR)
    oran = (hits / toplam) * 100
    skor_str = f"{hits}/{toplam} (%{oran:.0f})"
    print(f"\nDeğerlendirme Raporu: Recall@{k_degeri} ({RETRIEVER_TYPE}) = {skor_str}")
    
    # Değerlendirme sonuçlarını loglama
    takip_klasoru = Path(__file__).parent / "takip"
    takip_klasoru.mkdir(exist_ok=True)
    
    log_dosyasi = takip_klasoru / "eval-sonuclari.md"
    tablo_basligi = "| Tarih | Chunk Size | Overlap | k | Retriever | Recall@k | Not |\n|---|---|---|---|---|---|---|\n"
    
    # Dosya yoksa önce başlığı oluşturalım
    if not log_dosyasi.exists():
        log_dosyasi.write_text(tablo_basligi, encoding="utf-8")
        
    tarih = datetime.date.today().isoformat()
    yeni_satir = f"| {tarih} | {settings.chunk_size} | {settings.chunk_overlap} | {k_degeri} | {RETRIEVER_TYPE} | {skor_str} | baseline |\n"
    
    # Dosyaya yeni satırı ekliyoruz (append)
    with open(log_dosyasi, "a", encoding="utf-8") as f:
        f.write(yeni_satir)
        
    print(f"Sonuçlar başarıyla kaydedildi: {log_dosyasi}")


if __name__ == "__main__":
    main()

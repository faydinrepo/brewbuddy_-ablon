from pathlib import Path
import datetime
from app.core.config import settings
from app.services.rag import get_pgvector_store
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Arama algoritması seçimi: "hybrid", "similarity" veya "mmr"
RETRIEVER_TYPE = "hybrid"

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
    
    try:
        embeddings = GoogleGenerativeAIEmbeddings(model=settings.embed_model)
        store = get_pgvector_store(embeddings)
    except Exception as e:
        print(f"HATA: PGVector mağazası yüklenemedi: {e}")
        print("Lütfen önce 'python ingest.py' çalıştırın.")
        return
        
    k_degeri = 2
    hits = 0
    
    print("\n--- Sorular ve Arama Sonuçları ---")
    for soru, beklenen_kaynak in SORULAR:
        if RETRIEVER_TYPE == "hybrid":
            from app.services.hybrid_retriever import get_bm25_retriever, ReciprocalRankFusionRetriever
            bm25_retriever = get_bm25_retriever()
            vector_retriever = store.as_retriever(search_kwargs={"k": k_degeri})
            retriever = ReciprocalRankFusionRetriever(vector_retriever=vector_retriever, bm25_retriever=bm25_retriever, top_k=k_degeri)
            dönen_dokümanlar = retriever.invoke(soru)
        elif RETRIEVER_TYPE == "mmr":
            dönen_dokümanlar = store.max_marginal_relevance_search(soru, k=k_degeri, fetch_k=20)
        else:
            dönen_dokümanlar = store.similarity_search(soru, k=k_degeri)
            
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
    print(f"\nDeğerlendirme Raporu: Recall@{k_degeri} ({RETRIEVER_TYPE} - pgvector) = {skor_str}")
    
    takip_klasoru = Path(__file__).parent.parent / "takip"
    takip_klasoru.mkdir(exist_ok=True)
    
    log_dosyasi = takip_klasoru / "eval-sonuclari.md"
    tablo_basligi = "| Tarih | Chunk Size | Overlap | k | Retriever | Recall@k | Not |\n|---|---|---|---|---|---|---|\n"
    
    if not log_dosyasi.exists():
        log_dosyasi.write_text(tablo_basligi, encoding="utf-8")
        
    tarih = datetime.date.today().isoformat()
    yeni_satir = f"| {tarih} | {settings.chunk_size} | {settings.chunk_overlap} | {k_degeri} | {RETRIEVER_TYPE} (pgvector) | {skor_str} | T22 pgvector migration |\n"
    
    with open(log_dosyasi, "a", encoding="utf-8") as f:
        f.write(yeni_satir)
        
    print(f"Sonuçlar başarıyla kaydedildi: {log_dosyasi}")


if __name__ == "__main__":
    main()

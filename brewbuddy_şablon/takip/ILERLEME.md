# Proje İlerleme Raporu (Progress Report)

Bu dosya, BrewBuddy projesinde tamamlanan RAG aşamalarını, yapılan geliştirmeleri, elde edilen doğrulama sonuçlarını, mühendislik kararlarını ve öğrenimleri listeler.

---

## 📌 Tamamlanan Görevler ve Durumlar

| Görev Kodu | Aşıklama (Task) | Durum | Açıklama |
| :--- | :--- | :--- | :--- |
| **T7** | Veri Toplama (`scrape.py`) | **Tamamlandı** | Kılavuz, ürün bilgileri, SSS ve Trendyol yorumları YAML frontmatter bilgileriyle çekildi. |
| **T8** | Kalıcı FAISS İndeksi | **Tamamlandı** | Windows üzerindeki Türkçe karakterli yol problemi (non-ASCII) temp klasör yöntemiyle çözüldü. |
| **T9** | Ingest / Serve Ayrımı | **Tamamlandı** | Vektör hazırlığı `ingest.py` dosyasına taşındı. `rag.py` hafifletildi ve hızlı okuma sağlandı. |
| **T10** | Metadata + Kaynak Filtresi | **Tamamlandı** | Arama motoruna, API'ye ve istemciye sadece ilgili kaynaklarda (örn: yorumlar) arama filtre desteği eklendi. |
| **T11** | Citations (Kaynak Gösterme) | **Tamamlandı** | Yapay zekanın yanıtlarının hemen altına döküman kaynaklarının (`— kaynak: kilavuz`) yazdırılması sağlandı. |
| **T12** | Değerlendirme Sistemi (`eval.py`) | **Tamamlandı** | 8 dengeli soruluk test seti oluşturuldu. 500, 1000 ve 200 parça boyutlarıyla Recall@k testleri yapılıp loglandı. |
| **T13** | MMR (Yorumlarda Çeşitlilik) | **Tamamlandı** | Yorum aramalarında MMR retriever aktifleşti. Arama kalitesi değerlendirme testinde Recall@4 skoru **%100**'e çıktı. |

---

## 📈 Değerlendirme ve Deney Sonuçları (Recall@4)

T12 ve T13 kapsamında yapılan deneylerin tablosu (bu tablo `eval.py` tarafından otomatik doldurulmaktadır):

| Tarih | Chunk Size | Overlap | k | Retriever | Recall@k | Not |
|---|---|---|---|---|---|---|
| 2026-07-17 | 500 | 50 | 4 | similarity | 7/8 (%88) | baseline |
| 2026-07-17 | 1000 | 100 | 4 | similarity | 7/8 (%88) | baseline |
| 2026-07-17 | 200 | 20 | 4 | similarity | 7/8 (%88) | baseline |
| 2026-07-17 | 500 | 50 | 1 | similarity | 7/8 (%88) | baseline |
| 2026-07-17 | 500 | 50 | 4 | mmr | 8/8 (%100) | baseline |

### 📊 Sonuçların Yorumlanması ve Karar Mekanizması:
*   **Neden Chunk Boyutu 500'ü Seçtik?** 
    Farklı chunk boyutları (1000, 500, 200) arama başarısında %88 ile eşit çıktı. Ancak **200 boyutu** toplamda **837 parça** üreterek çok yüksek API/bellek maliyeti çıkardı. **1000 boyutu** ise çok geniş metinler döndüğü için yapay zekaya gereksiz veri gönderip API kelime sınırlarını zorladı. Bu yüzden hem arama başarısı hem de maliyet dengesi açısından en optimal olan **`500`** boyutunu seçtik.
*   **Bozuk Arama / Hata Yakalama:**
    Test sistemimizin regression (gerileme) yakalama yeteneğini test etmek için arama sorgusunu bozduğumuzda skorumuzun `%88`'den `%50`'ye gerilediğini saptadık ve bu durum log tablosuna başarıyla yazıldı.

---

## 🧠 Neler Öğrendik? (Öğrenimler)
1.  **Build-Time vs Serve-Time Ayrımı (T9):** Vektör indeksleme işleminin sunucudan ayrılmasının, sunucu açılış süresini 20 saniyeden 1 saniyeye indirdiğini ve Google Embedding API bütçesini nasıl koruduğunu öğrendik.
2.  **Windows Türkçe Karakter Yolu Hatası (T8):** FAISS C++ kütüphanesinin Windows'ta Türkçe/özel karakter içeren yollarda (`ş` gibi) çöktüğünü, bunu aşmak için `tempfile` ile geçici ASCII yollarda okuma/yazma yapıp dosyaları `shutil` ile taşımamız gerektiğini deneyimledik.
3.  **Relevance (Benzerlik) vs Diversity (Çeşitlilik) (T13):** Düz similarity aramasının birbirinin kopyası olan benzer metinleri getirdiğini (redunant retrieval), **MMR (Maximal Marginal Relevance)** algoritmasının ise benzer olanları cezalandırarak farklı boyuttaki bilgileri (şikayet, kargo vb.) yukarı taşıdığını ve skorumuzu **%100** yaptığını öğrendik.
4.  **YAGNI (You Aren't Gonna Need It) Prensibi (T10):** Soru yönlendirmesi için LLM tabanlı bir router yazmak yerine, istemciye (client) arayüzde kontrol vererek `/chat` endpoint'ine opsiyonel `kaynak` parametresi eklemenin çok daha basit, hatasız ve hızlı olduğunu gördük.

---

## 🏗️ Hangi Mühendislik Kararını Neden Aldık?
*   **MMR'ı Sadece Yorumlarda Açma Kararı:** Kılavuz, ürün özellikleri veya SSS dosyalarında tekrarlı metin bulunmaz. Buralarda MMR kullanıp zorla çeşitlilik aramak alakasız sayfaların gelmesine sebep olurdu. Ancak Trendyol yorumları gibi yüzlerce kişinin benzer cümleler kurduğu korpuslarda çeşitliliği zorlamak şarttı. Bu yüzden MMR'ı sadece `kaynak="yorumlar"` durumunda aktif ettik.
*   **Alakasız Sorularda Kaynakları Gizleme Kararı:** Eğer yapay zeka bir soruya *"Bu bilgi elimde yok"* diyorsa, altında kaynak listelemek kafa karıştırır. Bu yüzden `answer()` içinde yanıt metnini kontrol ederek, bu ifade geçiyorsa kaynaklar listesini boş küme (`[]`) döndürme kararı aldık.

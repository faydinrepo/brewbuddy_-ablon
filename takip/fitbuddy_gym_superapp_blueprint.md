# 🏋️‍♂️ FitBuddy / Gym Super-App — Master Konsept & Tam Mimari Dökümanı

> **Vizyon:** Bütün süreçleri **%100 Kanıta Dayalı İnsan Fizyolojisi, Biyoloji ve Biyokimya Kütüphaneleri (PubMed/ISSN/Guyton)** esaslarına göre çalışan, **Ağrı Giderici Bilimsel Rehabilitasyon & Esneme Yapısına** sahip, **Arkadaş Canlısı & Empatik Sohbet Yoldaşı** rolüne sahip, **Çapraz Takviye & Antrenman Harmanlama Motoruna** sahip, **Eklem/Kas Ağrısı Analizcisi & Doğal Gıda Öncelikli Semptom Motoruna** sahip, **Spor Psikolojisi & Mr. Olympia Şampiyon Zihniyetini** kullanıcılara serpiştiren, 4 aşamalı odaklanmış biyomekanik kas haritasını ve **Kişiselleştirilmiş AI Antrenman & Dönemleme Döngüsünü** tek bir çatı altında toplayan **Sporcu Odaklı Süper Uygulama (Super-App).**

---

## 📐 1. Sistem Mimarisi & Teknoloji Katmanı

BrewBuddy projemizde kurduğumuz **FastAPI + PostgreSQL + pgvector + SSE Streaming + React TS UI** mimarisi, bu projenin ana omurgasını oluşturacaktır.

```mermaid
graph TD
    subgraph Frontend ["📱 FitBuddy Gym Super-App UI"]
        TAB1["💬 1. Bilimsel RAG Asistanı & Empatik Sohbet Yoldaşı"]
        TAB2["🏋️‍♂️ 2. Hareketler Menüsü (Animasyonlu & Biyomekanik)"]
        TAB3["🧘‍♀️ 3. Ağrı Giderici Rehabilitasyon & Mobilite Menüsü"]
        TAB4["🌿 4. Doğal Besinler & Bilimsel Takviye Kütüphanesi"]
        TAB5["📊 5. AI Dönemleme, Eklem Sağlığı & Zihinsel Dayanıklılık"]
    end

    subgraph Backend ["⚡ FastAPI Core & AI Engines"]
        RAG_ENG["pgvector RAG Engine\n(Guyton Fizyoloji, PubMed, Biyokimya & Biyomekanik)"]
        REHAB_ENGINE["Bilimsel Ağrı Giderici Rehabilitasyon & Mobilite Engine"]
        PAIN_MODIFIER["Eklem/Kas Ağrısı Analizcisi & Antrenman Değiştirici Engine"]
        COMPANION_ENG["Empatik Sohbet & Yoldaşlık Engine\n(Günlük Sohbet & Yalnızlık Giderme)"]
        CROSS_ANALYZER["Çapraz Takviye, Antrenman & Haftalık Sinerji Engine"]
        NATURAL_FIRST_ENG["Doğal Besin Öncelikli & Eklem Sağlığı Engine"]
        OLYMPIA_MINDSET["Mr. Olympia Şampiyon Zihniyeti & Zihinsel Dayanıklılık Motoru"]
        PERIODIZATION_ENG["Haftalık AI Dönemleme & Adaptasyon Motoru"]
        DB[("PostgreSQL Database\n(Kullanıcı, Antrenman, Beslenme, Takviyeler, Biyometrik)")]
    end

    Frontend --> Backend
    Backend --> DB
```

---

## 📚 2. İnsan Fizyolojisi, Biyoloji, Biyokimya & Biyomekanik Akademik Kütüphaneleri

*(Detaylı Kullanıcı Notu: Bunu yapabilmek için fizyoloji ve biyoloji bilmek gerek o yüzden detaylı kütüphaneleri öğrenmek gerek. Çeşitli bilimsel makaleleri ve bilimsel yöntemlerle spor yapan insanların bilgilerini kaynaklarını derleyeceğiz. Sadece spor hareketleri olarak değil üstüne beslenme biçimleri kalori protein alımları amino asitlere kadar en ufak detayı dahil edip devasa bir bilgi kütüphanesi oluşturup bunu RAG sistemi ile sohbete çevireceğiz. İsteyen beslenmesinin makrosunu mikrosunu hesaplayacak isteyen hareketleri gym çalışma biçimlerini öğrenip uygulayacak chatbot ile karar verecek.)*

Sistemin sakatlık ağrısı ile kas ağrısını doğru ayırt edebilmesi ve metabolik tavsiye verebilmesi için veritabanımıza (**pgvector**) indekslenecek **Akademik Bilim Kütüphaneleri**:

### 🧬 A. İnsan Fizyolojisi & Metabolizma Kütüphanesi
* **Guyton and Hall Medical Physiology / Berne & Levy:** Kas kasılma mekanizmaları, ATP-PCr enerji sistemleri, glikojen sentezi ve kas lifi uyarım fizyolojisi.
* **ISSN (International Society of Sports Nutrition) & Examine Matrix:** İnsan klinik araştırmaları, amino asit profilleri (Lösin, İzolösin, Valin) ve takviyelerin biyoyararlanım haritaları.

### 🦴 B. Kinesiyoloji, Anatomi & Sakatlık Biyomekaniği Kütüphanesi
* **Kapandji Biomechanics of the Joints / Neumann Kinesiology:** Eklem hareket açıları (ROM), moment kolları, eklem kayma (shear) kuvvetleri ve eksenel kompresyon yükleri.
* **NSCA & PubMed Sakatlık Protokolleri:** Tendon iltihabı (tendinopati), eklem aşınması ve yapıcı kas ağrısı (DOMS) ayrım tanı kriterleri.

### 🥩 C. Besin Biyokimyası & Makro/Mikro Veritabanı
* **USDA FoodData Central & TürKomp:** Tüm besinlerin amino asit dizilimleri, mikro besinler (Magnezyum, Çinko, D3) ve kalori/makro biyokimya kütüphanesi.
* **Doğal Dil Besin Takibi:** 
  *(Detaylı Kullanıcı Notu: Tek tek yenilen besinlerin chatbota yazıldığı, botun da sağlam kaynaktan protein, karbonhidrat, kalori miktarlarını çektiği bir sistem eklenecek.)*
  * Kullanıcı yazar: *"Öğlen 200g tavuk göğsü, 150g pirinç pilavı yedim."* -> Sistem USDA veritabanından Protein, Karbonhidrat, Yağ ve Amino asitlerini (Lösin) çekip günlüğe kaydeder.

---

## 💊 3. Bilimsel Takviye Kütüphanesi & Semptom Öneri Motoru

*(Detaylı Kullanıcı Notu: Suplementlerin hepsinin olduğu bir sekme de olacak. Bilimsel değeri olan en baba araştırmalara dayanarak hepsinin yorumlarının yapıldığı bir sekme. Kullanıcı uykum geliyor dediğinde ona göre bot öneri yapacak, kullanıcı da sekmeden o supplementi inceleyebilecek, görünüşünü vs.)*

```mermaid
graph TD
    A[Kullanıcı Bildirimi: 'Uykum geliyor / Odaklanamıyorum'] --> B[Yapay Zeka Semptom Analizcisi]
    B --> C[En Baba Araştırmalara Dayalı Kanıta Dayalı Öneri\nÖrn: Magnezyum Bisglisinat & Sitrülin]
    C --> D[Yönlendirme Kartı: '👉 Takviyeler Sekmesinde İncele']
    D --> E[Takviyeler Sekmesi: 📸 Görsel + 🔬 Bilimsel Skor + 💊 Dozaj/Zamanlama]
```

### 🔹 1. Bağımsız Takviyeler (Supplement) Sekmesi
* Chatbot'tan bağımsız, kendi özel **"Takviyeler & Supplement Kütüphanesi"** menüsü.
* **Kapsamlı İçerik:** Kreatin Monohidrat, Sitrülin Malat, Beta Alanin, Magnezyum Bisglisinat, Aşvaganda, Kafein Anhidroz, Melatonin, ZMA, Whey Protein vb.

### 🔹 2. En Baba Araştırmalara Dayalı Bilimsel Derecelendirme & Görsel Kartlar
* **📸 Ürün Görünüşü & Görsel Kartı:** Takviyenin toz, kapsül veya likit form görselleri ve kutu/yapı görünüşü.
* **🔬 Bilimsel Kanıt Derecesi (Evidence Tier List):**
  * 🟢 **A-Tier (Kanıtlanmış):** PubMed meta-analizleriyle %100 etkinliği kanıtlanmış (Kreatin, Kafein, Sitrülin).
  * 🟡 **B-Tier (Koşullu):** Belirli durumlarda etkili (Aşvaganda, Beta Alanin).
  * 🔴 **C-Tier / Çöp (Pazarlama Yalanı):** Bilimsel karşılığı olmayan takviyeler hakkında dürüst uyarılar.
* **💊 Dozaj & Zamanlama (Timing):** Kullanım miktarı, zamanı (Örn: *Antrenmandan 30 dk önce 6g Sitrülin Malat*) ve yan etkileri.

### 🔹 3. Semptom / Durum Bazlı Akıllı AI Yönlendirmesi
* **Kullanıcı:** *"Son zamanlarda uykum geliyor, öğleden sonra enerjim düşüyor ve antrenmanda odağım dağılıyor."*
* **Yapay Zeka Yanıtı & Yönlendirmesi:**
  * *"Uyku kalitesi ve toparlanma için Magnezyum Bisglisinat ile Aşvaganda araştırmalarda öne çıkıyor. Antrenman odağı içinse Kafein Anhidroz etkili."*
  * **İnteraktif Kart:** **`[👉 Takviyeler Sekmesinde Magnezyum Bisglisinat'ı İncele]`** butonuna tıklayan kullanıcı doğrudan ilgili takviyenin bilimsel inceleme kartına ve görseline yönlendirilir.

---

## 🌿 4. Doğal Gıda Öncelikli Eklem/Kas Ağrısı Analizcisi & Ağrı Giderici Rehabilitasyon Motoru

*(Detaylı Kullanıcı Notu: Ağrıların geçmesi için bilimsel onaylanmış ufak çaplı egzersizleri hareketleri anlatan gösteren bir yapı da olabilir. Eklem ağrısı ve kas ağrısı olduğunda ne boyutta sıkıntılı olduğunu anlayacak ve ona göre antrenmanda değişiklik yapabilecek bot, bunu yapmanı tavsiye etmiyorum o yüzden istersen çıkaralım diye soracak ve onun geçmesi için tavsiyeler verecek eğer karşıdaki isterse. Mesela eklemleri ağrıyan birine uygun takviye önerebiliriz veya gıda da olabilir. Alternatif her zaman vardır ve doğallıktan yanayız.)*

```mermaid
graph TD
    A[Kullanıcı Bildirimi: 'Dizimde/Dirseğimde ağrı/sızı var'] --> B{Ağrı Türü & Şiddet Analizcisi}
    B -->|Sakatlık Riski / Keskin Sızı| C[Antrenman Değişiklik Uyarısı:\n'Bu hareketi yapmanı tavsiye etmiyorum, istersen çıkaralım mı?']
    C -->|Kullanıcı Onayı| D[Hareketi Çıkarma / Eklemi Yormayan Alternatifle Değiştirme]
    C -->|Kullanıcı İsteğine Bağlı| E[Ağrının Geçmesi İçin Doğal Gıda & İyileşme Protokolü]
    E --> F[1. İlikli Kemik Suyu, Zencefil/Zerdeçal\n2. 3D Animasyonlu Fizik Tedavi Egzersizleri]
```

### 🔹 1. "Doğallık ve Gerçek Gıda" İlkesi (Natural Food First)
* Yapay zeka hiçbir zaman ilk seçenek olarak fabrikasyon supplement satmaya çalışmaz. **Her zaman ilk önce doğadan gelen gerçek gıda alternatiflerini sunar.** Takviyeler sadece ikincil pratik seçenek olarak listelenir.

### 🔹 2. Ağrı Türü & Şiddet Boyutunun Tespiti (Pain Severity Rating)
* Bot kullanıcının belirttiği ağrının yapıcı kas ağrısı mı (DOMS) yoksa tendon/eklem sakatlık sızısı mı olduğunu boyutuna göre analiz eder.

### 🔹 3. Antrenmanda Dinamik Değişiklik & Kullanıcı Onaylı Çıkarma
* **Kullanıcı:** *"Incline Press yaparken sağ omuz ve dirsek eklemimde batan bir sızı hissediyorum."*
* **Yapay Zeka Uyarısı & Teklifi:**
  * ⚠️ *"Omuz ve dirsek eklemindeki bu keskin sızı sakatlık riski taşıyor. Bu durumda Incline Barbell Press yapmanı tavsiye etmiyorum. İstersen bu hareketi bugünkü antrenmanından çıkaralım mı yoksa ekleme yük bindirmeyen Nötr Tutuşlu Dumbbell Cable Press ile değiştirelim mi?"*

### 🔹 4. Bilimsel Onaylı Ağrı Giderici Rehabilitasyon & Mobilite Egzersizleri
Ağrı tespit edildiğinde yapay zeka kullanıcıya **fizik tedavi klinik araştırmalarıyla kanıtlanmış hafif rehabilitasyon hareketlerini** önerir ve gösterir:
* 🦴 **Omuz / Dirsek Sızısı İçin:** *Doorway Pec Stretch, Band Face Pulls, Scapular Wall Slides* (Rotator cuff rahatlatma).
* 🦵 **Diz / Tendon Ağrısı İçin:** *Poliquin Step-Ups, Isometric Spanish Squat Hold* (Diz kıkırdak ve tendon yükünü hafifletme).
* 🧘‍♂️ **Bel Ağrısı İçin:** *Cat-Cow Stretch, Bird-Dog, McGill Big 3* (Omurga dekompresyonu).
* 🎥 **Animasyonlu Rehabilitasyon Kartları:** Önerilen her rehabilitasyon hareketi için canlı **3D / GIF Animasyonu**, set/süre bilgisi (*Örn: 3 set x 30 saniye izometrik kasılma*) ve püf noktaları görsel olarak sunulur.

---

## 💊 5. Çapraz Takviye & Antrenman Harmanlama Motoru (Cross-Synergy Engine)

*(Detaylı Kullanıcı Notu: Diyalog sırasında aldığı takviyeleri söyleyince antrenman bilgisiyle ve o haftaki bilgilerle harmanlayıp şu durumlar şu yönden iyi/kötü diye yorumlar da yapacak.)*

```mermaid
graph TD
    A[Kullanıcı Bildirimi: 'Bugün Pre-workout ve Kafein aldım'] --> B[Çapraz Sinerji Motoru]
    B --> C[O Günkü Antrenman Saatini & Haftalık Yorgunluk Skorunu Çek]
    C --> D[Yapay Zeka Harmanlanmış Analizi]
    D -->|✅ Olumlu Yön| E[Güç Çıktısı & Performans Artışı]
    D -->|⚠️ Olumsuz / Riskli Yön| F[Gece Uyku Kalitesi Düşüşü & Recovery Riski]
    E --> G[Kişiselleştirilmiş İyileştirme Tavsiyesi]
    F --> G
```

### 🔹 1. Çapraz Veri Harmanlama (Data Fusion)
Kullanıcı diyalog esnasında kullandığı takviyeleri söylediğinde yapay zeka bunu tek başına değerlendirmez; **o günkü antrenman saati, antrenman şiddeti ve o haftaki toparlanma/uyku verileriyle harmanlar.**

### 🔹 2. Diyalog İçi "İyi / Kötü" Yön İncelemesi (Örnek Senaryo)
* **Kullanıcı:** *"Bugün saat 20:00'deki antrenmandan önce 300mg Kafein içeren Pre-workout aldım, gece de uyuyamayınca Melatonin içtim."*
* **Yapay Zeka Harmanlanmış Analizi:**
  * ✅ **Olumlu Yön (Güç & Performans):** *"Ağır Bacak antrenmanında 300mg Kafein almak mekanik güç çıktını %8 artırmış ve RPE zorlanma hissini düşürmüş, bu yönüyle harika."*
  * ⚠️ **Olumsuz / Riskli Yön (Zamanlama & Toparlanma Kusuru):** *"Ancak akşam 20:00 antrenmanında yüksek kafein almak Derin Uyku (REM) kaliteni düşürdüğü için gece Melatonin almak zorunda kalmışsın. Kafeinin yarılanma ömrü 6 saattir; bu durum haftalık toparlanma (recovery) skorunu %15 düşürebilir."*
  * 💡 **Çapraz İyileştirme Tavsiyesi:** *"Akşam antrenmanlarında Kafein yerine Sitrülin Malat + Pump takviyesi veya taze pancar suyu tercih etmek, uykunu bozmadan aynı kas pompalama etkisini sağlayacaktır."*

---

## 🤝 6. Arkadaş Canlısı & Empatik Sohbet Yoldaşı Modülü (Friendly Companion Engine)

*(Detaylı Kullanıcı Notu: Sadece gym konuşmaya gerek yok, sıkıldığında basit diyalogları da karşılayabilmek lazım, karşıdaki yalnız hissetmemeli.)*

```mermaid
graph TD
    A[Kullanıcı Mesajı: 'Bugün işte çok yoruldum, canım sıkkın'] --> B{Niyet & Mod Analizcisi}
    B -->|Spor Dışı / Günlük Sohbet| C[Empatik Yoldaş Modu\nSıcak, Samimi & Dinleyen Arkadaş Dili]
    B -->|Spor / Beslenme| D[Spor Bilimi & RAG Modu]
    C --> E[Sporu Dayatmadan Rahatlatıcı Sohbet\n'Bugün sporu düşünme, kahveni al anlat nasıl geçti günün?']
```

### 🔹 1. Sadece Bir Spor Robotu Değil, Bir Yaşam Yoldaşı
* Yapay zeka sadece RPE, makro, kalori konuşan soğuk bir makine değildir.
* Kullanıcı canı sıkıldığında, yalnız hissettiğinde, işte/okulda yorulduğunda veya sadece muhabbet etmek istediğinde **samimi, sıcak ve arkadaş canlısı bir sohbete geçer.**

### 🔹 2. Yalnızlık Hissini Gideren Samimi İletişim Dili (Örnek Senaryo)
* **Kullanıcı:** *"Bugün işte herkes üstüme geldi, çok yoruldum, canım hiçbir şey yapmak istemiyor."*
* **Yapay Zeka Yanıtı:**
  * *"Bazen sadece zihnini boşaltmak ve dinlenmek en iyi karardır. Bugün sporu, kaloriyi hiç düşünme. Geç koltuğuna, güzel bir çay veya kahve al. İstersen anlat, dinliyorum; ne oldu işte?"*
* **Denge (Balance):** Kullanıcı günlük sohbet etmek istediğinde asla zorla antrenman veya beslenme muhabbeti açmaz; kullanıcının moduna göre şekil alır.

---

## 🧍 7. 4 Aşamalı Kas Haritası & Biyomekanik Motoru (Ağırsağlam Modeli)

*(Detaylı Kullanıcı Notu: Ağırsağlam'ın insan figürü üzerinden kas grubu seçip ona yönelik hareketleri sıraladığı ve o hareketin hangi bölgeyi ne kadar fazla çalıştırdığını renklerle ifade ettiği bir fikir uygulanacak. Sekme sekme bölümler olacak beslenme hareketler gibi. Hareketler bölümünde hareketlerin yapılışı yararları gereklilikleri ve gereksizliği negatif pozitif düzeyde belirlenecek, hangi hareketin ne kadar iyi olduğunu seviyelerle karşılaştırarak analiz edeceğiz.)*

*(Detaylı Kullanıcı Notu: Kas haritası 5 aşamadan oluşacak ancak kas gelişimine etki etmeyecek kısımları koymayabiliriz, mesela seviye 1 pasif kaslar gizlenebilir. İzole ve compound hareketler aynı değerlendirilmeyecek. Mesela güç çalışmak isteyen birine aynı antrenmanı tavsiye etmeyiz; patlayıcılık, calisthenics gibi parametreler de var. İzolede bir bölgeye aşırı vuran harekette bir bölge kırmızı olacak ama compound'da turuncu olabilir farklı kas grupları devreye girdiği için.)*

### 🎨 Odaklanmış 4 Aşamalı Renk & Aktif Aktivasyon Skalası

| Seviye / Renk | Aktivasyon Oranı | Tanım & Biyomekanik Karşılığı | Örnek |
|---|---|---|---|
| 🔴 **Seviye 4 (Maksimum İzole)** | **%90 - %100** | Hedeflenen tek kas lifine doğrudan noktusal aşırı gerilim *(İzole hareket)* | *Pec Deck Fly (Göğüs), Cable Lateral Raise (Yan Omuz)* |
| 🟠 **Seviye 3 (Yüksek Compound)** | **%75 - %90** | Çok eklemli ana hareket, yüksek yük ama yardımcı kaslara dağılmış | *Barbell Bench Press (Göğüs), Barbell Squat (Quadriceps)* |
| 🟡 **Seviye 2 (Orta / İkincil)** | **%50 - %75** | Harekete ikincil olarak katılan güçlü yardımcı kaslar (Synergists) | *Bench Press'teki Triceps ve Ön Omuz aktivasyonu* |
| 🟢 **Seviye 1 (Stabilizör / Denge)**| **%25 - %50** | Dengeyi sağlayan ve eklem/omurgayı sabitleyen kaslar | *Squat'taki Core / Karın ve Erector Spinae aktivasyonu* |
| 🚫 **Pasif Kaslar (Gizli)** | **%0 - %25** | Kas gelişimine etki etmeyen pasif alanlar haritada gösterilmez | *Temiz Görsel Odak* |

---

## 🔁 8. Kişiselleştirilmiş AI Antrenman & Canlı Koçluk Döngüsü

### 1. 🎯 Aşama 1: Onboarding & Hedef Tanımlama
*(Detaylı Kullanıcı Notu: Gelişim antrenman kalitesi gibi parametreler olacak. Ben her şeyden önce söyleyeceğim amacım şu, şöyle bir stil belirledim bu şekilde olmasını istiyorum diye. Bot bana bir roadmap çıkaracak, gelişim çubuğu oluşturacak, kısa vadeli planlar verecek. Bu bilgileri öğrendiği şeylerden alacak.)*
* **Çıktılar:** Kısa vadeli hedefler, **Gelişim İlerleme Çubuğu (Progress Bar)** ve Kişiselleştirilmiş Yol Haritası (Roadmap).

### 2. 🏋️‍♂️ Aşama 2: Canlı Antrenman İçi Rehberlik
*(Detaylı Kullanıcı Notu: Ben spora gidip o hareketleri yapacağım, bilmiyorsam soracağım bot beni o sekmeye yönlendirecek, öğrenip yapacağım. O hareketin dinlenme süresini göreceğim, peşinden hangi hareketi yapmam daha faydalı olur onu söyleyecek bu şekilde bitireceğim.)*
* **Yönlendirme:** Bilinmeyen harekete tıklayınca animasyonlu hareketler sekmesine otomatik geçiş.
* **Akıllı Dinlenme Sayacı:** Bileşikte 3 dk, izolede 90 sn sayaç.
* **Sonraki Sıradaki En Faydalı Hareket Önerisi:** Antrenman sırasındaki kas yorgunluğuna göre sıradaki en ideal egzersiz önerisi.

### 3. 📝 Aşama 3: Gün Sonu Raporlama & Beslenme Eksiklik Analizi
*(Detaylı Kullanıcı Notu: Sonra bota rapor vereceğim; nasıldı, neler yaptım. O da analiz edecek ve günü kaydedecek. Antrenman şiddeti beslenmeyi de doğrudan etkiliyor; boy, kütleye ve antrenmana göre özelleşmiş şu kadar şu besinden miktardan almalısın gibi bir konuşma olacak. Kullanıcı her zaman bu değerleri yakalayamayabilir, o zaman da yediği içtiğini yazdığında alınan değerleri ona gösterip şurada şu eksik var ve etkisi şu şekilde olur gibi bilgilendirme geçeceğiz.)*
* **Fizyolojik Etki Analizi:** Protein/Karbonhidrat eksikliğinde kas protein sentezine (MPS) ve toparlanmaya olan biyolojik etki açıklaması ve anında telafi tavsiyesi.

### 4. 📈 Aşama 4: 5 Günlük / Haftalık AI Değerlendirme & Gelecek Hafta Adaptasyonu
*(Detaylı Kullanıcı Notu: Bot bana başta haftada 5 gün önerdiyse veya ben 5 istediysem 5 günün sonunda o günün analizi üstüne haftalık analiz verecek. Ne seviyede gelişim sağladım, neler eksikti, neler doğruydu, tavsiyeler, düşünceler, hacim ve mekanik gerilim yeterli miydi gibi bir özet. Ve bu sonraki haftaki roadmap'i etkiler çünkü kişiselleştirilmiş istiyorum.)*
* **Adaptive Periodization:** Haftalık analiz doğrudan gelecek haftanın antrenman şiddetini, set sayılarını ve yol haritasını günceller.

---

## 🔬 9. %100 Kanıta Dayalı Spor Bilimi & Hedef Motoru

*(Detaylı Kullanıcı Notu: Mesela yağ yakmak isteyen birine öneriler de değişebilir, tamamen kişiye göre şekil alacak ve her şey bilimsel olacak, tüm süreçler böyle.)*

```mermaid
graph TD
    A[Kullanıcı Hedefi & Biyometrik Profil] --> B{%100 Kanıta Dayalı Spor Bilimi Motoru}
    B -->|🔥 Hedef: Yağ Yakımı / Definasyon| C[Kontrollü Kalori Açığı (-300/500 kcal)\nYüksek Protein Kalkanı (2.2 - 2.6g/kg)\nKas Kaybını Korumaya Yönelik Antrenman]
    B -->|💪 Hedef: Kas Hacmi / Bulking| D[Kontrollü Kalori Fazlası (+200/400 kcal)\nGlikojen Doluluğu & Yüksek Mekanik Gerilim\n6-12 Tekrar Hipertrofi Odaklılık]
    B -->|⚡ Hedef: Maksimum Güç / Power| E[Merkezi Sinir Sistemi SSS Toparlanması\n3-5 Dk Dinlenme & 1-5 Tekrar Bileşik Yükleme]
```

* **🔥 Yağ Yakımı (Definasyon):** 300-500 kcal açık, 2.2-2.6g/kg Protein Kalkanı.
* **💪 Kas Hacmi (Bulking):** +200/400 kcal temiz artış, yüksek mekanik gerilim.
* **⚡ Maksimum Güç (Powerlifting):** SSS toparlanması, 1-5 tekrar, bileşik yükleme.

---

## 🧠 10. Spor Psikolojisi & Mr. Olympia Şampiyon Zihniyeti

*(Detaylı Kullanıcı Notu: Bu işin psikolojisi de önemli. Yorulmaması, destekleyici olmak gibi detayları da boğmadan serpiştirmek gerek. Spor psikolojisi, Mr. Olympia'ların motivasyon taktikleri gibi bilgilere de veritabanında kayıt edilebilir.)*

* **Destekleyici Koçluk Dili:** Kullanıcıyı veriyle boğmadan empati kurma: *"Tutarlılık Mükemmellikten Üstündür!"*
* **Olympia Kütüphanesi:** Arnold (Visualization), Dorian Yates (Pain Barrier), Ronnie Coleman (Cue Words) taktikleri.

---

## 📑 11. Geliştirme Öncelik Haritası (Roadmap)

```text
Faz 1 (MVP)      : Fizyoloji/Biyokimya RAG Chatbot + Empatik Sohbet Yoldaşı + Besin Takip
Faz 2 (Doğal/Rehab): Ağrı Giderici Rehabilitasyon Egzersizleri & Bilimsel Supplement Kütüphanesi
Faz 3 (Anatomi)  : Odaklanmış 4 Aşamalı Kas Haritası (İzole/Compound) + Animasyonlu Menü
Faz 4 (AI Koçluk): Canlı Rehberlik + Şiddete Bağlı Beslenme & Haftalık AI Dönemleme Motoru
Faz 5 (Gelecek)  : Vücut Simetrisi & Fotoğraf Analizi (Gelecek Aşama)
```

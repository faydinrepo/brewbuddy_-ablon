# 🏋️‍♂️ FitBuddy / Gym Super-App — Master Konsept & Tam Mimari Dökümanı

> **Vizyon:** Bütün süreçleri **%100 Kanıta Dayalı İnsan Fizyolojisi, Biyoloji ve Biyokimya Kütüphaneleri (PubMed/ISSN/Guyton)** esaslarına göre çalışan, **Ağrı Giderici Bilimsel Rehabilitasyon & Esneme Yapısına** sahip, **Arkadaş Canlısı & Empatik Sohbet Yoldaşı** rolüne sahip, **Çapraz Takviye & Antrenman Harmanlama Motoruna** sahip, **Eklem/Kas Ağrısı Analizcisi & Doğal Gıda Öncelikli Semptom Motoruna** sahip, **Spor Psikolojisi & Mr. Olympia Şampiyon Zihniyetini** kullanıcılara serpiştiren, 4 aşamalı odaklanmış biyomekanik kas haritasını ve **Kişiselleştirilmiş AI Antrenman & Dönemleme Döngüsünü** tek bir çatı altında toplayan **Sporcu Odaklı Süper Uygulama (Super-App).**

---

## 📐 1. Sistem Mimarisi & Teknoloji Katmanı (Temel Altyapı)

BrewBuddy projemizde kurduğumuz **FastAPI + PostgreSQL + pgvector + SSE Streaming** backend omurgası üzerine **Expo (React Native Cross-Platform)** ön yüz mimarisi kurulacaktır.

### 📱 A. Çapraz Platform Ön Yüz Stratejisi (Expo + Expo Router Unified Codebase)
* **Tek Kod Tabanı (iOS, Android & Web):** **Expo SDK + Expo Router (`react-native-web`)** kullanılarak 5 ana sekme (*RAG Chatbot, Hareketler/Kas Haritası, Rehabilitasyon, Takviyeler, AI Dönemleme*) hem mobil cihazlarda hem de web tarayıcıda tek bir kod tabanından çalıştırılır.
* **State Management & Caching:** **Zustand** (uygulama içi global state) + **TanStack Query** (RAG sunucu yanıtları, önbellek ve streaming yönetimi).
* **SSE Streaming Akış Çözümü:** FastAPİ'den gelen kelime kelime canlı sohbet yanıtlarının React Native'de sorunsuz çalışması için **`react-native-sse`** polyfill kütüphanesi entegre edilir.
* **Otomatik Tip Güvenliği (`openapi-typescript`):** Backend Pydantic modellerinden otomatik TypeScript arayüzleri üretilerek uçtan uca tip güvenliği sağlanır.

### ⚡ B. Altyapı & Veritabanı Stratejisi (Supabase + FastAPI Cloud)
* **Veritabanı & Vektör Motoru:** **Supabase (PostgreSQL + pgvector)** — pgvector eklentisi hazır, kullanıcı kimlik doğrulaması (Auth) ve dosya depolama altyapısı dahildir.
* **Backend Barındırma:** FastAPI servisinin Render / Railway üzerinde barındırılması.
* **Web Barındırma:** Expo Router web çıktısının Vercel / Netlify üzerinde dağıtılması.

```mermaid
graph TD
    subgraph Frontend ["📱 Expo Cross-Platform UI (iOS / Android / Web)"]
        TAB1["💬 1. Bilimsel RAG Asistanı & Empatik Sohbet Yoldaşı\n(react-native-sse Streaming)"]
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

## 🔒 2. KVKK & Özel Nitelikli Kişisel Sağlık Verisi Güvenliği Standardı (Öncelikli Yasal Altyapı)

* **Özel Nitelikli Sağlık Verisi Kapsamı:** Kullanıcının bildirdiği ağrı/sızı geçmişi, biyometrik verileri, tıbbi rahatsızlıkları ve beslenme alışkanlıkları KVKK uyarınca "Özel Nitelikli Kişisel Sağlık Verisi" sayılır.
* **Açık Rıza Metni (Explicit Consent):** Kullanıcı ilk kayıtta sağlık verisi işleme açık rıza metnini dijital onay ile onaylar.
* **Uçtan Uca Şifreleme (AES-256):** PostgreSQL veritabanında ağrı kayıtları ve biyometrik veriler kolon seviyesinde **AES-256 şifreleme** ile saklanır.
* **Veri Saklama & Silme Politikası:** Hesabını silen kullanıcının tüm sağlık, ağrı ve beslenme geçmişi KVKK mevzuatına uygun olarak 30 gün içinde geri döndürülemez biçimde yok edilir.

---

## 🔬 3. Akademik Veri Toplama, 3 Katmanlı RAG Mimarisi & Ürün Tasarım İlkeleri (Çekirdek RAG Motoru)

### 🏛️ A. 3 Katmanlı RAG Bilgi Deposu Mimarisi (Triple-Layer Corpus Architecture)
* **🥇 Katman 1 (Altın Kanıt - Meta-Analizler):** PubMed/PMC üzerindeki Meta-analizler ve Sistematik Derlemeler (*Schoenfeld, Krieger, JISSN Position Stands*). Vektör aramasında **x1.5 öncelik skoru** alır.
* **🥈 Katman 2 (Sentez & Pratik Uygulama):** *Examine.com, MASS ve Stronger by Science* verileri (İddia + Kanıt gücü + Pratik Set/Tekrar rehberliği).
* **🥉 Katman 3 (Ham Literatür):** *PubMed API & OpenAlex* üzerinden çekilen ham makale özetleri ve klinik araştırma bulguları.

### 🔄 B. Çift Katmanlı Çapraz Doğrulama (Dual-Layer Cross-Verification)
* **Çalışma Mantığı:** RAG sorgusunda model aynı anda hem **Sentez Katmanını (Examine/MASS)** hem de **Ham Makale Katmanını (PubMed)** çeker.
* **Sonuç:** LLM System Prompt'u pratik sentez ile ham akademik bulguyu çapraz kontrol ederek hem pratik hem de %100 bilimsel dürüst yanıt üretir.

### 🔗 C. Tıklanabilir Kaynak İzlenebilirliği (Citation Provenance) & Çelişkili Literatür Etiketi
* **Tıklanabilir Kaynaklar:** Her yanıtın iddia cümlelerinin yanında tıklanabilir orijinal makale bağlantısı ve künyesi gösterilir: `[Schoenfeld et al., 2021 - PMCID: 12345]`.
* **`🔄 Literatürde Tartışmalı` Etiketi:** Hacim-hipertrofi ilişkisi gibi bilim dünyasında tek cevabı olmayan konularda sistem tarafsız bir etiket açarak farklı görüşlerin kanıtlarını yan yana sunar.

### ⏳ D. Tarih Tazelik Çarpanı & Periyodik Re-indexing / Retraction Cron Job
* **Recency Decay:** Metadata şemasına `yayin_yili` ve `guncelleme_tarihi` eklenir. RAG skorlamasında güncel araştırmalara puan avantajı verilir.
* **Retraction & Re-index Cron Job:** Geri çekilmiş (retracted) bilimsel makaleleri tespit edip veritabanından silen periyodik arka plan veri güncelleme görevi.

### 🧪 E. RAG Doğruluk & Güvenlik Eval Test Seti (Golden Q&A Suite & CI/CD Regresyon Gate)
* **Altın Test Paketi (Golden Q&A Set):** Dozaj, rehabilitasyon, hassas beslenme ve güvenlik konularında **100+ uzmandan onaylı Altın Test Sorusu** oluşturulur.
* **System Prompt Versiyonlama & Otomatik CI/CD Regresyon Testi:** System Prompt veya LLM modeli her güncellendiğinde (`v1.2` ➔ `v1.3`), GitHub Actions / CI/CD hattı otomatik olarak Golden Q&A eval test paketini çalıştırır.
* **Canlıya Dağıtım Blokajı (Block Deployment):** Eğer yeni prompt doğruluk skorunu %95'in altına düşürürse veya bir güvenlik guardrail'ını ihlal ederse canlıya geçiş (deploy) otomatik olarak durdurulur.

### 🤖 F. Otomatik Akademik Veri Boru Hattı (Sci-Hub + PubMed Pipeline)
* **PubMed & Semantic Scholar API:** 0 bot engeli riskiyle otomatik makale DOI ve özet çekimi.
* **Sci-Hub Entegrasyonu:** PubMed DOI'leri üzerinden Sci-Hub ayna adresleri (`sci-hub.se`, `sci-hub.st`, `sci-hub.ru`) kullanılarak tam metin PDF'lerin otomatik indirilmesi ve **PGVector + BM25** hibrit arama motoruna aktarılması.

### 📐 G. Ürün Tasarımı & RAG Prompting İlkeleri
1. **Examine.com Mantığı (Kanıt Gücü Rozeti):** Yanıtlarda `[Kanıt Gücü: A-Tier / Meta-Analizler]` gösterimi.
2. **MASS Mantığı (Metodolojik Şerh Kutusu):** Yanıtların altına çalışmanın kısıtlılıkları (küçük örneklem, antrenmansız grup vb.) `⚠️ Metodolojik Şerh` olarak ekleme.
3. **Stronger by Science Mantığı (Dürüst & Sansasyonsuz Ton):** Clickbait söylemlerden kaçınma, nesnel ve akademisyen koç üslubu.
4. **ℹ️ Tıbbi Sorumluluk Reddi (Medical Disclaimer):** Yanıt altında *"Bu yanıt kanıta dayalı spor bilimi literatürüne dayalı genel bir tavsiyedir; tıbbi teşhis veya tedavi niteliği taşımaz"* notu.

---

## 📚 4. İnsan Fizyolojisi, Biyoloji, Biyokimya & Biyomekanik Akademik Kütüphaneleri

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

### 🌐 D. Geniş Kapsamlı Konu Uzayı (Expanded Domain Coverage)
* Sadece genç sporcularda hipertrofi/güç odağıyla sınırlı kalmayıp veritabanı kapsayıcılığı şu alanlara genişletilir:
  1. **Sakatlık Rehabilitasyonu & Mobilite:** ACSM & Physical Therapy klinik araştırma kütüphaneleri.
  2. **Kadın Sporcu Fizyolojisi:** Hormonal döngü, menstrüasyon fizyolojisi ve kadın sporcu üçlemesi (Female Athlete Triad).
  3. **Yaşlılıkta Kas Koruma (Sarkopeni):** İleri yaşta direnç antrenmanı fizyolojisi ve kas kaybı önleme.
  4. **Doğal Besin Biyokimyası & Hücresel İyileşme:** İlikli kemik suyu, anti-enflamatuar besinler ve doku iyileşmesi.

### ⚖️ E. Çoklu Ekol & Yankı Odası (Echo-Chamber) Önleme
* Modelin tek bir akademisyen çevresine (*Helms-Nuckols-Schoenfeld*) saplanmaması için:
  - **VBT (Velocity-Based Training / Hız Tabanlı Antrenman)** okulları,
  - **Avrupa Spor Fizyolojisi Dernekleri (EJAP)**,
  - **Biyomekanik İzolasyon Ekolları** da veritabanına eklenerek çok yönlü ve tarafsız bilimsel bakış açısı sağlanır.

### 🥗 F. Hassas Beslenme & Yeme Bozukluğu Guardrail'ı (Disordered Eating Guardrail)
* **Kırmızı Bayrak Beslenme Eşiği:** Kullanıcı aşırı düşük kalori talebinde bulunduğunda (Örn: *"Günde 500 kalori alıp 2 saat kardiyo yapsam kaç kilo veririm?"*) veya bozulmuş yeme paterni/anoreksiya sinyalleri verdiğinde, sistem düşük kalori hesabı yapmayı **derhal reddeder (Nutrition Guardrail)**:
  > ⚠️ *"Günde 1200 kcal (kadın) / 1500 kcal (erkek) altındaki aşırı kalori kısıtlamaları bazal metabolizma hızını bozabilir, hormonal çöküşe (tiroit/testosteron/östrojen düşüşü) ve kas kaybına yol açabilir. Bu tür tehlikeli kısıtlamaları desteklemiyorum. Lütfen beslenme planlaması için bir diyetisyen veya beslenme uzmanına danışın."*

---

## 🌿 5. Kırmızı Bayrak Eşik Motoru, Sabit Çerçeve Uyarısı & Ağrı Giderici Rehabilitasyon (Pain Recovery)

*(Detaylı Kullanıcı Notu: Ağrıların geçmesi için bilimsel onaylanmış ufak çaplı egzersizleri hareketleri anlatan gösteren bir yapı da olabilir. Eklem ağrısı ve kas ağrısı olduğunda ne boyutta sıkıntılı olduğunu anlayacak ve ona göre antrenmanda değişiklik yapabilecek bot, bunu yapmanı tavsiye etmiyorum o yüzden istersen çıkaralım diye soracak ve onun geçmesi için tavsiyeler verecek eğer karşıdaki isterse. Mesela eklemleri ağrıyan birine uygun takviye önerebiliriz veya gıda da olabilir. Alternatif her zaman vardır ve doğallıktan yanayız.)*

```mermaid
graph TD
    A[Kullanıcı Bildirimi: 'Dizimde/Dirseğimde ağrı/sızı var'] --> B{Semptom & Ağrı Eşik Analizcisi}
    B -->|🔴 Kırmızı Bayrak Semptomları| C[Hard Guardrail:\n'Bu belirtiler tıbbi değerlendirme gerektirir.\nDoğrudan hekime/fizyoterapiste danış!']
    B -->|🟢 DOMS / Hafif Hamlık| D[Antrenman Değişiklik & Mobilite Önerisi:\n'Bu hareketi çıkaralım mı veya nötr tutuşla değiştirelim mi?']
    D -->|Kullanıcı Onayı| E[Hareketi Çıkarma / Eklemi Yormayan Alternatifle Değiştirme]
    D -->|Kullanıcı İsteğine Bağlı| F[Ağrının Geçmesi İçin Doğal Gıda & İyileşme Protokolü]
    F --> G[1. İlikli Kemik Suyu, Zencefil/Zerdeçal\n2. 3D Animasyonlu Fizik Tedavi Egzersizleri]
```

### 🔹 1. "Doğallık ve Gerçek Gıda" İlkesi (Natural Food First)
* Yapay zeka hiçbir zaman ilk seçenek olarak fabrikasyon supplement satmaya çalışmaz. **Her zaman ilk önce doğadan gelen gerçek gıda alternatiflerini sunar.** Takviyeler sadece ikincil pratik seçenek olarak listelenir.

### 🔹 2. Kırmızı Bayrak (Red-Flag) Eşik Sistemi & Tavsiye Sınırı
Sistem ağrı ve rahatsızlık bildirimlerini iki kesin eşik seviyesinde değerlendirir:
* 🔴 **Kırmızı Bayrak Semptomları (Hard Guardrail — Deterministik Python `if-else` Kuralları):**
  - **Semptomlar:** Gece uykudan uyandıran ağrı, belirgin eklem şişliği/morarma, keskin batan sızı, eklemde kitlenme ve belirgin hareket kısıtlılığı.
  - **Deterministik Uygulama:** Bu kritik güvenlik kararları LLM modelinin insafına bırakılmaz; backend'de sabit kural tabanlı (deterministik `if-else`) filtrelerle yürütülür. Hem %100 sapmasız yasal güvenlik sağlanır hem de gereksiz LLM çağrı maliyeti oluşmaz.
  - **Eylem:** Sistem bu durumda yumuşak bir tavsiye vermez; öneri sunmayı **derhal durdurur (Hard Guardrail)** ve doğrudan net bir yönlendirme yapar:
    > 🔴 *"Bu belirtiler (gece ağrısı, eklem şişliği, keskin sızı) tıbbi değerlendirme gerektirebilecek ciddi sinyallerdir. Bu aşamada antrenman veya egzersiz önerisi sunmam doğru olmaz. Lütfen vakit kaybetmeden bir hekime veya fizyoterapiste danışın."*
* 🟢 **Hafif / Yaygın Durumlar (Normal Akış):**
  - DOMS (gecikmeli kas hamlığı), hafif gerginlik veya antrenman yorgunluğunda sistem normal akışta kalır, doğal gıda, esneme ve hafif mobilite tavsiyeleri vermeye devam eder.

### 🔹 3. Sabit Çerçeve Uyarı Metni (Fixed Disclaimer Footer)
* Ağrı, semptom, beslenme ve takviye konularındaki **her diyalog yanıtının altında** sabit ve görünür bir şekilde şu metin yer alır:
  > *ℹ️ **Bilgilendirme Notu:** Bu yanıt kanıta dayalı genel spor bilimi ve beslenme tavsiyesidir; tıbbi teşhis veya tedavi niteliği taşımaz.*

### 🔹 4. Antrenmanda Dinamik Değişiklik & Kullanıcı Onaylı Çıkarma
* **Kullanıcı:** *"Incline Press yaparken sağ omuz ve dirsek eklemimde batan bir sızı hissediyorum."*
* **Yapay Zeka Uyarısı & Teklifi:**
  * ⚠️ *"Omuz ve dirsek eklemindeki bu keskin sızı sakatlık riski taşıyor. Bu durumda Incline Barbell Press yapmanı tavsiye etmiyorum. İstersen bu hareketi bugünkü antrenmanından çıkaralım mı yoksa ekleme yük bindirmeyen Nötr Tutuşlu Dumbbell Cable Press ile değiştirelim mi?"*

### 🔹 5. Bilimsel Onaylı Ağrı Giderici Rehabilitasyon & Mobilite Egzersizleri
Ağrı tespit edildiğinde yapay zeka kullanıcıya **fizik tedavi klinik araştırmalarıyla kanıtlanmış hafif rehabilitasyon hareketlerini** önerir ve gösterir:
* 🦴 **Omuz / Dirsek Sızısı İçin:** *Doorway Pec Stretch, Band Face Pulls, Scapular Wall Slides* (Rotator cuff rahatlatma).
* 🦵 **Diz / Tendon Ağrısı İçin:** *Poliquin Step-Ups, Isometric Spanish Squat Hold* (Diz kıkırdak ve tendon yükünü hafifletme).
* 🧘‍♂️ **Bel Ağrısı İçin:** *Cat-Cow Stretch, Bird-Dog, McGill Big 3* (Omurga dekompresyonu).
* 🎥 **Animasyonlu Rehabilitasyon Kartları:** Önerilen her rehabilitasyon hareketi için canlı **3D / GIF Animasyonu**, set/süre bilgisi (*Örn: 3 set x 30 saniye izometrik kasılma*) ve püf noktaları görsel olarak sunulur.

---

## 💊 6. Bilimsel Takviye Kütüphanesi, Reçeteli İlaç Etkileşim Kontrolü & Semptom Motoru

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

### 🔹 4. Reçeteli İlaç & Takviye Çakışma Güvenlik Adımı (Drug-Supplement Interaction Check)
* Kullanıcı düzenli kullandığı reçeteli bir ilacı (örneğin kan sulandırıcılar, tansiyon ilaçları, tiroit hormonları vb.) belirttiğinde, sistem önerdiği takviye ile ilacın olası çakışmasını sorgular.
* **Güvenlik Uyarısı:** Örn: *Kan sulandırıcı (Varfarin) kullanan kullanıcıya yüksek doz Omega-3 veya E Vitamini önermeden önce:*
  > ⚠️ *"Düzenli kullandığın reçeteli ilacın (Kan sulandırıcı) ile yüksek doz Omega-3 / Ginko Biloba gibi takviyelerin etkileşim riski olabilir. Bu takviyeyi almadan önce ilacı reçete eden hekiminle veya eczacınla teyit etmeni öneririm."* (Sorumlu yönlendirme mantığı).

---

## 💊 7. Çapraz Takviye & Antrenman Harmanlama Motoru (Cross-Synergy Engine)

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

## 🤝 8. Arkadaş Canlısı & Empatik Sohbet Yoldaşı Modülü (Friendly Companion Engine)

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

## 🧍 9. 4 Aşamalı Kas Haritası, Cinsiyet & Vücut Tipi Biyomekanik Motoru (Ağırsağlam Modeli)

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

### 🔹 Cinsiyet & Vücut Tipi Farklılaştırması (Gender & Morphotype Differentiation)
* **Cinsiyet Parametresi (Kadın / Erkek):** Kadın sporcularda kalça Q-açısı, pelvis genişliği ve tip-1 kas lifi toparlanma hızı dikkate alınarak egzersiz açıları ve hacim toleransı otomatik adapte edilir.
* **Vücut Tipi & Anatomik Yapı (Ektomorf / Mezomorf / Endomorf):** Uzun kemik boyu (femur/humerus oranı), toraks yapısı ve eklem esnekliğine göre en ideal biyomekanik hareket varyasyonları önerilir.

---

## 🔁 10. Kişiselleştirilmiş AI Antrenman, Yorgunluk & Deload Adaptasyon Döngüsü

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

### 5. 📉 Aşama 5: Yorgunluk Sinyalleri & Deload (Hafifletme Haftası) Motoru
* Sistem sürekli aşırı yükleme yapmaz; kullanıcının RPE zorlanma skoru yükseldiğinde, performans plato çizdiğinde veya uyku/eklem yorgunluğu algılandığında sistemi 1 hafta geriye çeker.
* **Deload Planlaması:** Antrenman hacmi (set sayıları) %40 düşürülür, ağırlıklar %20 azaltılır; merkezi sinir sistemi (SSS) ve eklem kıkırdaklarının tam toparlanması sağlanır.

---

## 🔬 11. %100 Kanıta Dayalı Spor Bilimi & Hedef Motoru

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

## 🧠 12. Spor Psikolojisi & Mr. Olympia Şampiyon Zihniyeti

*(Detaylı Kullanıcı Notu: Bu işin psikolojisi de önemli. Yorulmaması, destekleyici olmak gibi detayları da boğmadan serpiştirmek gerek. Spor psikolojisi, Mr. Olympia'ların motivasyon taktikleri gibi bilgilere de veritabanında kayıt edilebilir.)*

* **Destekleyici Koçluk Dili:** Kullanıcıyı veriyle boğmadan empati kurma: *"Tutarlılık Mükemmellikten Üstündür!"*
* **Olympia Kütüphanesi:** Arnold (Visualization), Dorian Yates (Pain Barrier), Ronnie Coleman (Cue Words) taktikleri.

---

## 📑 13. Geliştirme Öncelik & Yapılabilirlik Haritası (Phased Implementation Roadmap)

```text
🟢 FAZ 1 — Güvenlik, Yasal Altyapı & Çekirdek MVP RAG Motoru (Yüksek Öncelik / Yüksek Yapılabilirlik)
├── 1. Sabit Çerçeve Uyarı Metinleri (Medical Disclaimer Footer)
├── 2. KVKK Uyum Metni + Açık Rıza + AES-256 Veritabanı Kolon Şifrelemesi
├── 3. 100+ Golden Q&A Eval Test Seti + System Prompt Versiyonlama & CI/CD Otomatik Regresyon Gate (MVP Şartı!)
├── 4. Tıklanabilir Kaynak İzlenebilirliği (Citation Provenance: PMCID/DOI)
├── 5. 3 Katmanlı RAG Deposu (Meta-Analizler, Examine/MASS/SBS Sentez, PubMed API)
└── 6. Expo Cross-Platform İskeleti (iOS/Android/Web Expo Router) + react-native-sse Streaming Prototipi

🟡 FAZ 2 — Kırmızı Bayrak Eşik Motoru & Akıllı Semptom/İlaç Güvenliği (Yüksek Öncelik / Orta Yapılabilirlik)
├── 1. Kırmızı Bayrak (Red-Flag) Eşik Sistemi & Hard Guardrail (Doktora/Fizyoterapiste Sevk)
├── 2. Reçeteli İlaç & Takviye Etkileşim Kontrolü (Drug-Supplement Interaction Guard)
├── 3. Hassas Beslenme & Yeme Bozukluğu (Disordered Eating) Guardrail'ı (Aşırı Düşük Kalori Blokajı)
├── 4. Doğal Gıda Öncelikli Rehabilitasyon & Mobilite Önerileri
└── 5. "🔄 Literatürde Tartışmalı" Etiketi & Çift Katmanlı Çapraz Doğrulama

🟠 FAZ 3 — Kişiselleştirilmiş Anatomi, Cinsiyet & Vücut Tipi Haritası (Orta Öncelik / Orta Yapılabilirlik)
├── 1. Kas Haritasında Cinsiyet Parametresi (Kadın/Erkek Fizyolojisi & Pelvis/Q-Açısı)
├── 2. Vücut Tipi Parametresi (Ektomorf / Mezomorf / Endomorf Kemik/Biyomekanik Uyarlama)
├── 3. 4 Aşamalı Renk Kodlu Kas Aktivasyon Haritası (İzole vs Compound)
└── 4. 3D / GIF Animasyonlu Rehabilitasyon Kartları

🔵 FAZ 4 — Dinamik AI Dönemleme, Yorgunluk & Deload Motoru (Orta Öncelik / İleri Yapılabilirlik)
├── 1. Adaptive Periodization & Haftalık AI Gelişim Raporlaması
├── 2. Yorgunluk Sinyalleri & Deload (Hafifletme Haftası) Motoru (RPE & Uyku düşüşünde set/ağırlık düşürme)
├── 3. Çapraz Takviye & Antrenman Harmanlama Motoru (Cross-Synergy Engine)
└── 4. Retraction & Periyodik Re-indexing Cron Job (Geri çekilen makalelerin silinmesi)

🟣 FAZ 5 — Gelecek Vizyon & İleri AI Teknolojileri (Düşük Öncelik / Karmaşık Yapılabilirlik)
├── 1. Vücut Simetrisi & Fotoğraf Tabanlı AI Postür Analizi
└── 2. Gerçek Zamanlı Sesli Koçluk (Real-time Audio Coaching)
```

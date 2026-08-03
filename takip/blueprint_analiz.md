# Eski Blueprint Analizi — `fitbuddy_gym_superapp_blueprint.md`

> Amaç: eski dokümandaki her maddeyi *işe yarar / kırpılırsa yarar / çöp / sonraki spec* diye ayırmak, `blueprint_ferhat.md`'ye ne ekleneceğine buradan karar vermek.

**Lejant:** 🟢 MVP'ye alındı · 🟡 Kırpılarak alınabilir · 🔴 Çöp veya yanlış · ⏭️ Sonraki spec

---

## Bölüm bölüm

| § | Madde | Karar | Gerekçe |
|---|---|---|---|
| 1 | Expo + FastAPI + Postgres/pgvector + SSE | 🟢 | Aynen alındı. Doğru ve ücretsiz. |
| 1 | Mermaid'deki **8 ayrı "Engine"** | 🔴 | Sahte mimari. Sekizinin de gerçek karşılığı ayrı bir servis değil, **bir prompt veya bir if bloğu**. Kutu çizmek modül yaratmıyor. |
| 1 | `openapi-typescript` ile uçtan uca tip | 🟡 | Doğru fikir, Faz 6 detayı. Blueprint'te yer kaplamasına gerek yok. |
| 2 | KVKK, açık rıza, AES-256, 30 gün silme | 🟢 | Aynen alındı. Sağlık verisi işlenen üründe pazarlık konusu değil. |
| 3A | 3 katmanlı RAG korpusu | 🟡 | "3 katman" gereksiz mimari. Değerli olan tek şey **`kanit_seviyesi` metadata alanı** — o alındı, katman kavramı atıldı. |
| 3B | Çift katmanlı çapraz doğrulama (aynı anda 2 korpus çekme) | 🔴 | Her sorguda retrieval'ı ve token'ı ikiye katlar, ölçülebilir kazancı yok. Skorlama çarpanı aynı işi bedavaya yapıyor. |
| 3C | Tıklanabilir kaynak künyesi (PMID/DOI) | 🟢 | Ürünün en değerli tek özelliği. Alındı. |
| 3C | "🔄 Literatürde tartışmalı" etiketi | 🟢 *(kırpılarak)* | Otomatik çelişki tespiti pahalı; **konu bazlı manuel `tartismali` bayrağı** olarak MVP'ye alındı. |
| 3D | Tarih tazelik çarpanı | 🟢 | Tek satır skorlama çarpanı, bedava. Alındı. |
| 3D | Retraction temizleme cron job | ⏭️ | Korpus ~500 chunk iken gereksiz. Korpus büyüyünce. |
| 3E | Golden Q&A + CI regresyon kapısı | 🟢 | Alındı, 100+ yerine 30 soru + 15 guardrail testi. Sayı fetişi değil, kapsam önemli. |
| 3F | **Sci-Hub pipeline** | 🔴 | **Telif ihlali.** Ticarileşecek bir sağlık uygulamasının temeline konulamaz. PMC/OpenAlex/Unpaywall açık erişim yeterli. |
| 3G | Kanıt gücü rozeti / metodolojik şerh / dürüst ton / disclaimer | 🟡🟢 | Rozet ve disclaimer 🟢 alındı. "Metodolojik şerh kutusu" çalışma başına kısıtlılık metadata'sı ister — 🟡 opsiyonel. |
| 4A | Guyton, Berne & Levy fizyoloji kitapları | 🔴 | Program yazmaya katkısı yok. RAG'a tam kitap koymak sinyal/gürültü oranını düşürür. |
| 4B | Kapandji / Neumann biyomekanik | 🔴 | Rehabilitasyon scope'una ait; MVP'de karşılığı yok. |
| 4C | USDA FoodData / TürKomp | 🟢 **ama düzeltilerek** | Eski plan bunu RAG'a koyuyordu — **en kritik hata.** Makro sayısı vektörden çekilirse LLM sayı uydurur. **SQL tablosu + `ara_besin` tool'u** oldu. |
| 4C | Doğal dil besin takibi | 🟢 | Alındı — `log_kaydet` düğümü. |
| 4D | Kadın fizyolojisi / sarkopeni / rehabilitasyon genişlemesi | ⏭️ | Her biri ayrı korpus + ayrı guardrail. MVP'yi 3 katına çıkarır. |
| 4E | Yankı odası önleme (çoklu ekol) | 🟢 *(kırpılarak)* | Niyet doğru ama eski hali ölçülemez. MVP'ye **ölçülebilir kural** olarak alındı: tek `yazar_grubu` korpusun %40'ını aşamaz, `ingest.py` eşikte durur. |
| 4F | Yeme bozukluğu guardrail'ı (kalori tabanı) | 🟢 | Alındı, deterministik kural. |
| 5 | Kırmızı bayrak **deterministik if-else** kararı | 🟢 | Eski dokümanın en isabetli mühendislik kararı. Aynen alındı. |
| 5 | Sabit disclaimer alt bilgisi | 🟢 | Alındı. |
| 5 | Rehabilitasyon egzersizleri + 3D/GIF kartlar | ⏭️ | Ayrı ürün. Klinik doğrulama ve içerik üretimi gerektirir. |
| 5 | "Doğallık ve gerçek gıda önce" ilkesi | 🟡 | İdeoloji, kanıt değil. Zaten beslenme planı gerçek gıdadan kuruluyor; ayrı bir "ilke" olarak koda girmesi gereksiz. |
| 6 | Takviye kütüphanesi sekmesi | ⏭️ | Statik içerik projesi. Agent'a bir şey öğretmiyor. |
| 6 | **Reçeteli ilaç–takviye etkileşim kontrolü** | 🔴 motor olarak / 🟢 beyan olarak | Etkileşim **motoru** yarım yapılırsa tehlikeli — eksik uyarı, hiç uyarı vermemekten kötüdür; MVP takviye önermediği için gereksiz. Ama **onboarding'de ilaç/hastalık beyanı → guardrail bayrağı** MVP'ye alındı: yoğunluk kısıtı + hekim onayı uyarısı tetikler, etkileşim taraması yapmaz. |
| 7 | Çapraz sinerji motoru (kafein × antrenman saati) | 🔴 | Örnek çıktıdaki *"gücünü %8 artırmış", "recovery skorunu %15 düşürebilir"* gibi sayılar **uydurma kesinlik**. "%100 bilimsel dürüstlük" iddiasıyla doğrudan çelişiyor. |
| 8 | Empatik sohbet yoldaşı | 🟡 | Motor değil, **ton talimatı**. Graftaki `sohbet` düğümü + system prompt ile karşılanır. |
| 9 | 4 aşamalı renk kodlu kas haritası | ⏭️ | Ayrı ürün (görsel + veri). Ama **`egzersiz` tablosundaki birincil/ikincil kas alanı** aynı fikrin MVP'ye yarayan çekirdeği — o alındı. |
| 9 | Ektomorf / mezomorf / endomorf uyarlaması | 🔴 | Somatotip bazlı program farklılaştırmasının kanıt desteği yok. Kanıta dayalı iddia eden üründe olmaz. |
| 9 | Cinsiyete göre "Q-açısı ile egzersiz açısı adaptasyonu" | 🔴 | Uydurma spesifiklik. Cinsiyet zaten BMR hesabına giriyor; ötesi desteklenmiyor. |
| 10 | 5 aşamalı AI antrenman döngüsü | 🟢 | **MVP'nin çekirdeği bu.** Aşama 1-3-4-5 alındı. |
| 10 | Aşama 2: canlı antrenman içi rehberlik | 🟡 | Set işaretleme + dinlenme sayacı UI'da var; "sıradaki en faydalı hareket" önerisi ⏭️. |
| 10 | Deload motoru (RPE + plato → hacim %40 ↓) | 🟢 | Alındı — `deload_gerekli_mi`. |
| 11 | Hedef bazlı kalori/protein sayıları | 🟢 | Sayılar sağlam. Ama "motor" değil, **`hesapla_makro` fonksiyonu**. |
| 12 | Spor psikolojisi / Mr. Olympia zihniyeti | 🔴 | Arnold'ın görselleştirmesi anekdot, kanıt değil. Kanıta dayalılık iddia eden korpusa giremez. En fazla ton. |
| 13 | 5 fazlı yol haritası | 🟡 | Fazlar **özelliğe göre** sıralanmış, **bağımlılığa göre** değil. Doğrulama kriteri yok. Yeniden yazıldı. |

---

## Genel yapısal sorunlar

| Sorun | Açıklama |
|---|---|
| **"Engine" enflasyonu** | 8 motor sayılıyor, hiçbirinin arayüzü/girdisi/çıktısı tanımlı değil. Kutu ≠ modül. |
| **Uydurma kesinlik** | "%8 güç artışı", "%15 recovery düşüşü", "%100 etkinliği kanıtlanmış" — dürüstlük iddiasıyla çelişen sahte hassasiyet. |
| **Yapım planı değil** | Veri modeli yok, API yüzeyi yok, tool sözleşmesi yok, doğrulama kriteri yok. Kaynak listesi + özellik dilek listesi. |
| **Scope**| 13 bölüm × 5 sekme × 5 faz. Tek kişinin bitiremeyeceği hacim; hangisinin önce geldiği belirsiz. |
| **En kritik teknik hata** | Sayısal referans veriyi (besin makroları, egzersiz listeleri) RAG'a koymak. Halüsinasyona doğrudan davetiye. |

---

## Sonuç: sayılarla

| Karar | Adet |
|---|---|
| 🟢 MVP'ye alındı (3'ü kırpılarak) | 17 |
| 🟡 Kırpılarak alınabilir — ertelendi | 7 |
| 🔴 Çöp / yanlış | 11 |
| ⏭️ Sonraki spec | 7 |

Ertelenen 🟡'ler: metodolojik şerh kutusu, `openapi-typescript`, "doğal gıda önce" ilkesi, empatik motor→ton indirgemesi, canlı antrenman içi "sıradaki hareket" önerisi, kas haritası metadata genişletmesi, faz haritası detayı.

Eski dokümanın **iyi olduğu yer:** güvenlik refleksi (deterministik kırmızı bayrak, KVKK, disclaimer, yeme bozukluğu eşiği) ve kaynak künyesi takıntısı. Bunlar aynen korundu.

Eski dokümanın **kötü olduğu yer:** mimariyi kutu çizerek anlatması, sayısal veriyi RAG'a koyması, ve MVP ile vizyonu ayırmaması.

import os
import requests
from pathlib import Path
from datetime import date
from pypdf import PdfReader

# Verileri kaydedeceğimiz klasörü (data/) tanımlıyoruz
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

KILAVUZ_URL = "https://dam.versuni.com/m/613d223b9c57025/original/User-Manual-Philips-4400-5500-Series-Fully-Automatic-Espresso-Machines.pdf"

def cek_kilavuz():
    """
    Philips Kullanım Kılavuzu PDF dosyasını indirir, 
    Türkçe olan sayfaları ayıklar ve temizleyerek data/kilavuz.md dosyasına yazar.
    """
    print("1. Kılavuz PDF indiriliyor...")
    
    # PDF'i geçici olarak diske indirmek için yol belirliyoruz
    gecici_pdf_yolu = DATA_DIR / "gecici_kilavuz.pdf"
    
    # requests kütüphanesi ile dosyayı internetten çekiyoruz
    response = requests.get(KILAVUZ_URL, stream=True)
    response.raise_for_status() # Eğer indirme başarısız olursa hata fırlatır
    
    with open(gecici_pdf_yolu, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
            
    print("PDF başarıyla indirildi. Türkçe sayfalar ayıklanıyor...")
    
    # pypdf ile indirilen PDF'i okuyoruz
    reader = PdfReader(gecici_pdf_yolu)
    
    secilen_metinler = []
    
    # PDF 562 sayfa. Türkçe bölüm 442 ile 459. sayfalar arasında (1-indexed).
    # Yazılım dünyasında sayfalama 0'dan başladığı için:
    # Sayfa 442 -> İndeks 441
    # Sayfa 459 -> İndeks 458 (459 dahil olması için range'de 459 yazarız çünkü range son değeri dahil etmez)
    for sayfa_no in range(441, 459):
        sayfa = reader.pages[sayfa_no]
        metin = sayfa.extract_text()
        if metin:
            secilen_metinler.append(metin)
            
    # Tüm Türkçe sayfaların metinlerini birleştiriyoruz
    tum_metin = "\n\n".join(secilen_metinler)
    
    # PDF'ten gelen kırık satırları temizleme:
    # 1. Satır sonundaki tire ve alt satıra geçişleri temizleyelim (örn: "kah-\nve" -> "kahve")
    tum_metin = tum_metin.replace("-\n", "")
    
    # 2. Düz metin akışındaki satır sonu (\n) karakterlerini tek boşluğa çevirelim ki cümleler bölünmesin.
    lines = tum_metin.split("\n")
    duzgun_satirlar = []
    for line in lines:
        cleaned_line = line.strip()
        if cleaned_line:
            duzgun_satirlar.append(cleaned_line)
    
    temiz_metin = "\n".join(duzgun_satirlar)
    
    # YAML Frontmatter (Bilgi Kartı) oluşturuyoruz
    bugun = date.today().isoformat()
    frontmatter = f"""---
kaynak: kilavuz
baslik: Philips EP5547/90 Kullanım Kılavuzu (Türkçe)
url: {KILAVUZ_URL}
cekildi: {bugun}
---

"""
    
    # Hedef dosyamız olan data/kilavuz.md dosyasına yazıyoruz
    hedef_md = DATA_DIR / "kilavuz.md"
    with open(hedef_md, "w", encoding="utf-8") as f:
        f.write(frontmatter + temiz_metin)
        
    print(f"Kılavuz başarıyla kaydedildi: {hedef_md}")
    
    # İndirdiğimiz devasa geçici PDF dosyasını temizliyoruz
    if gecici_pdf_yolu.exists():
        os.remove(gecici_pdf_yolu)

URUN_URL = "https://www.trendyol.com/philips/ep5547-90-tam-otomatik-espresso-ve-kahve-makinesi-p-822489334"

def cek_urun():
    """
    Trendyol ürün sayfasından başlık, fiyat ve teknik özellikleri çekerek data/urun.md olarak kaydeder.
    """
    print("2. Trendyol ürün bilgileri çekiliyor...")
    from scrapling.fetchers import StealthyFetcher
    
    fetcher = StealthyFetcher()
    page = fetcher.fetch(URUN_URL, network_idle=True)
    
    # 1. Başlık Çekme
    title = page.css('h1::text').get()
    if title:
        title = title.strip()
    else:
        raise ValueError("Ürün başlığı bulunamadı!")
        
    # Markayı da ekleyelim (Örn: "Philips EP5547/90...")
    if "philips" not in title.lower():
        title = "Philips " + title
        
    # 2. Fiyat Çekme
    price = page.css('.new-price::text').get() or page.css('.price-current-price::text').get()
    if price:
        price = price.strip()
    else:
        price = "Bilinmiyor"
        
    # 3. Teknik Özellikler Çekme (Eşleştirme yöntemiyle)
    specs = {}
    attribute_containers = page.css('.attributes')
    for container in attribute_containers:
        items = container.css('div[class*="attribute-item"]')
        for item in items:
            val = item.css('.value::text').get()
            if val:
                val = val.strip()
                key = item.xpath('./span/text()').get() or item.xpath('text()').get()
                if not key:
                    all_text = " ".join([t.strip() for t in item.css('::text').getall() if t.strip()])
                    key = all_text.replace(val, "").strip()
                else:
                    key = key.strip()
                if key:
                    specs[key] = val
                    
    # Markdown içeriğini oluşturma
    markdown_content = f"# {title}\n\n"
    markdown_content += f"**Fiyat:** {price}\n\n"
    markdown_content += "## Teknik Özellikler\n\n"
    if specs:
        for k, v in specs.items():
            markdown_content += f"- **{k}:** {v}\n"
    else:
        markdown_content += "*Özellik bilgisi bulunamadı.*\n"
        
    # YAML Frontmatter (Yapay zeka için metadata kartı)
    bugun = date.today().isoformat()
    frontmatter = f"""---
kaynak: urun
baslik: Philips EP5547/90 Ürün Özellikleri ve Fiyatı
url: {URUN_URL}
cekildi: {bugun}
---

"""
    
    hedef_md = DATA_DIR / "urun.md"
    with open(hedef_md, "w", encoding="utf-8") as f:
        f.write(frontmatter + markdown_content)
        
    print(f"Ürün bilgileri başarıyla kaydedildi: {hedef_md}")

YORUMLAR_URL = "https://www.trendyol.com/philips/ep5547-90-tam-otomatik-espresso-ve-kahve-makinesi-p-822489334/yorumlar"

def tarih_formatla(tarih_spans):
    """
    ['28', 'Kasım', '2025'] gibi bir listeyi '2025-11-28' formatına çevirir.
    """
    aylar_map = {
        "ocak": "01", "şubat": "02", "mart": "03", "nisan": "04",
        "mayıs": "05", "haziran": "06", "temmuz": "07", "ağustos": "08",
        "eylül": "09", "ekim": "10", "kasım": "11", "aralık": "12"
    }
    if len(tarih_spans) == 3:
        gun, ay_adi, yil = tarih_spans
        gun_str = gun.strip().zfill(2)
        ay_str = aylar_map.get(ay_adi.strip().lower(), "01")
        yil_str = yil.strip()
        return f"{yil_str}-{ay_str}-{gun_str}"
    return " ".join(tarih_spans)

def cek_yorumlar():
    """
    Trendyol yorumlar sayfasından dinamik kaydırma yaparak en az 50 yorum çeker,
    puan ve tarihleri formatlayıp data/yorumlar.md olarak kaydeder.
    """
    print("3. Trendyol kullanıcı yorumları çekiliyor...")
    from scrapling.fetchers import StealthyFetcher
    import re
    
    def scroll_action(page):
        print("Yorumlar yükleniyor, aşağı kaydırılıyor...")
        # En az 50 yorum garanti olsun diye 10 kez aşağı kaydırıyoruz
        for i in range(10):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(2000)
            
    fetcher = StealthyFetcher()
    page = fetcher.fetch(YORUMLAR_URL, network_idle=True, page_action=scroll_action)
    
    reviews = page.css('div.review')
    print(f"Toplam tespit edilen yorum etiket sayısı: {len(reviews)}")
    
    if not reviews:
        raise ValueError("Yorumlar sayfası yüklenemedi veya yorum etiketleri bulunamadı!")
        
    yorum_satirlari = []
    
    for item in reviews:
        # 1. Kullanıcı adı
        name = item.css('.detail-item.name::text').get()
        if name:
            name = name.strip()
        else:
            name = "Gizli Kullanıcı"
            
        # 2. Tarih
        tarih_spans = item.css('.detail-item.date span::text').getall()
        tarih_spans = [t.strip() for t in tarih_spans if t.strip()]
        date_str = tarih_formatla(tarih_spans)
        
        # 3. Puan (Yıldız sayısı) hesaplama
        full_star = item.css('.star-rating-full-star')
        rating = 5 # varsayılan 5 yıldız
        if full_star:
            style = full_star.xpath('@style').get() or ''
            match = re.search(r'padding-inline-end:\s*([\d\.]+)px', style)
            if match:
                padding = float(match.group(1))
                missing_stars = round(padding / 16.7143)
                rating = 5 - missing_stars
                rating = max(1, min(5, rating))
                
        # 4. Yorum metni
        text = item.css('span.review-comment > span::text').get()
        if not text:
            # Okunamayan veya boş yorumları atlayalım
            continue
        text = text.strip().replace("\n", " ") # Satır içi kırılmaları düzleştirelim
        
        # Görevin istediği format: - **4.5/5** (Ayşe K., 2026-05-02): metin...
        yorum_satirlari.append(f"- **{rating}/5** ({name}, {date_str}): {text}")
        
    # Benzersiz ve temiz en az 50 yorum olmalı
    # Eğer yorum sayısı 50'den azsa hata verelim
    if len(yorum_satirlari) < 50:
        raise ValueError(f"Kabul kriteri karşılanamadı! Sadece {len(yorum_satirlari)} adet yorum çekilebildi. (En az 50 gerekli)")
        
    # YAML Frontmatter
    bugun = date.today().isoformat()
    frontmatter = f"""---
kaynak: yorumlar
baslik: Philips EP5547/90 Kullanıcı Yorumları
url: {YORUMLAR_URL}
cekildi: {bugun}
---

"""
    
    # Markdown içeriği
    markdown_content = "\n".join(yorum_satirlari)
    
    hedef_md = DATA_DIR / "yorumlar.md"
    with open(hedef_md, "w", encoding="utf-8") as f:
        f.write(frontmatter + markdown_content)
        
    print(f"Yorumlar başarıyla kaydedildi: {hedef_md} (Toplam: {len(yorum_satirlari)} yorum)")

DESTEK_URL = "https://www.philips.com.tr/c-p/EP5547_90/5500-serisi-tam-otomatik-espresso-makinesi/destek"

def cek_sss():
    """
    Philips destek sayfasından SSS / sorun giderme makale linklerini otomatik keşfeder,
    tarayıcı (StealthyFetcher) ile her bir makale detayını indirip temizler
    ve data/sss.md olarak kaydeder.
    """
    print("4. Philips SSS / sorun giderme bilgileri çekiliyor...")
    from scrapling.fetchers import StealthyFetcher
    import re
    
    # 1. Ana destek sayfasını yükleyip detay linklerini bulalım
    fetcher = StealthyFetcher()
    main_page = fetcher.fetch(DESTEK_URL, network_idle=True)
    html_content = main_page.body.decode('utf-8', errors='ignore')
    
    # c-f (FAQ) veya c-t (Troubleshooting) linklerini buluyoruz
    urls = re.findall(r'https://www.philips.com.tr/c-[ft]/[^\\\"\'\s<>]+', html_content)
    urls = [u.replace('\\/', '/') for u in urls]
    urls = list(set(urls))
    
    if not urls:
        raise ValueError("Destek sayfasından makale linkleri bulunamadı!")
        
    print(f"Toplam {len(urls)} adet makale keşfedildi. İçerikler çekiliyor...")
    
    markdown_lines = []
    
    # 2. Her bir makale detayını gezelim
    for idx, url in enumerate(urls):
        print(f"  [{idx+1}/{len(urls)}] {url} çekiliyor...")
        try:
            page = fetcher.fetch(url, network_idle=True)
            
            # Soru (H1)
            question = page.css('h1::text').get()
            if question:
                question = question.strip()
            else:
                continue
                
            main_el = page.css('main')
            if main_el:
                main_text = main_el[0].get_all_text()
            else:
                main_text = page.css('body')[0].get_all_text()
                
            # Slicing
            start_pos = main_text.find(question)
            if start_pos != -1:
                content = main_text[start_pos + len(question):]
            else:
                content = main_text
                
            # Alt bilgi temizleyiciler
            end_markers = [
                "Bu sayfadaki bilgiler aşağıdaki modeller için geçerlidir",
                "Yukarıdaki açıklama sorunuzu yanıtladı mı",
                "Sıkça Sorulan Sorular",
                "Haber bültenimize abone olun"
            ]
            
            end_pos = len(content)
            for marker in end_markers:
                pos = content.find(marker)
                if pos != -1 and pos < end_pos:
                    end_pos = pos
                    
            clean_answer = content[:end_pos].strip()
            
            # Satır satır temizlik ve ekmek kırıntıları (breadcrumbs) filtresi
            raw_lines = [l.strip() for l in clean_answer.split("\n") if l.strip()]
            clean_lines = []
            for line in raw_lines:
                if line.lower() in ["destek ana sayfası", "philips destek", question.lower()]:
                    continue
                # Eğer yazı çok kısa veya menü elemanı gibiyse (örn: "Ürünler", "Destek") atlayalım
                if line in ["Ürünler", "Destek", "Kişisel bakım", "Ev ürünleri", "Ses ve görüntü", "Aydınlatma", "Sağlık"]:
                    continue
                clean_lines.append(line)
                
            answer_text = "\n".join(clean_lines).strip()
            if not answer_text:
                continue
                
            # Her bir soru-cevap çiftini markdown başlığı olarak ekleyelim
            markdown_lines.append(f"### Soru: {question}\n\n{answer_text}\n")
            
        except Exception as e:
            print(f"  HATA: {url} yüklenirken sorun oluştu: {e}")
            continue
            
    if not markdown_lines:
        raise ValueError("Makale içeriklerinden hiçbiri başarıyla çekilemedi!")
        
    # YAML Frontmatter
    bugun = date.today().isoformat()
    frontmatter = f"""---
kaynak: sss
baslik: Philips EP5547/90 Sıkça Sorulan Sorular ve Sorun Giderme
url: {DESTEK_URL}
cekildi: {bugun}
---

# Sıkça Sorulan Sorular ve Sorun Giderme

"""
    
    full_markdown = frontmatter + "\n".join(markdown_lines)
    
    hedef_md = DATA_DIR / "sss.md"
    with open(hedef_md, "w", encoding="utf-8") as f:
        f.write(full_markdown)
        
    print(f"Philips SSS başarıyla kaydedildi: {hedef_md} (Toplam: {len(markdown_lines)} makale)")

if __name__ == "__main__":
    cek_kilavuz()
    cek_urun()
    cek_yorumlar()
    cek_sss()




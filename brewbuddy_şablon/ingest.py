from pathlib import Path
import tempfile
import shutil
import os
from app.core.config import settings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS

DATA_DIR = Path(__file__).parent / "data"
INDEX_DIR = Path(__file__).parent / "index"


def parse_markdown_with_frontmatter(file_path):
    """
    Markdown dosyasını okur, en tepedeki YAML frontmatter bloğunu ayıklar,
    içindeki alanları sözlük olarak döndürür ve gövde metnini ayırır.
    """
    content = file_path.read_text(encoding="utf-8")
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            frontmatter_str = parts[1]
            body = parts[2].strip()
            frontmatter = {}
            for line in frontmatter_str.split("\n"):
                if ":" in line:
                    k, v = line.split(":", 1)
                    frontmatter[k.strip()] = v.strip()
            return frontmatter, body
    return {}, content


def safe_save_faiss(store, index_dir):
    """
    FAISS indeksini Windows'taki Türkçe karakterli klasör yolu sorunundan
    kaçınmak için önce geçici bir ASCII klasöre yazar, ardından asıl hedefe kopyalar.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        store.save_local(str(temp_path))
        if index_dir.exists():
            shutil.rmtree(index_dir)
        shutil.copytree(str(temp_path), str(index_dir))


def main():
    print("İndeksleme işlemi başlatılıyor...")
    
    # 1. data/ altındaki tüm markdown belgelerini el ile YAML frontmatter temizleyerek yükleme
    docs = []
    for f in DATA_DIR.glob("*.md"):
        print(f"Dosya okunuyor ve ayıklanıyor: {f.name}")
        frontmatter, body = parse_markdown_with_frontmatter(f)
        kaynak = frontmatter.get("kaynak", "bilinmiyor")
        
        # Temizlenmiş gövde metni ve metadata ile Document nesnesi oluşturma
        doc = Document(
            page_content=body,
            metadata={"kaynak": kaynak, "source": f.name}
        )
        docs.append(doc)
        
    if not docs:
        print("Hata: data/ klasöründe markdown belgesi bulunamadı!")
        return

    # 2. Belgeleri parçalara ayırma (chunking)
    print(f"Belgeler parçalara bölünüyor (Boyut: {settings.chunk_size}, Overlap: {settings.chunk_overlap})...")
    parcalar = RecursiveCharacterTextSplitter(chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap).split_documents(docs)
    print(f"Toplam {len(parcalar)} adet parça oluşturuldu.")

    # 3. Embedding oluşturma ve FAISS vektör tabanına kaydetme
    print("Embedding'ler oluşturuluyor ve FAISS indeksine ekleniyor...")
    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embed_model)
    store = FAISS.from_documents(parcalar, embeddings)
    
    # 4. İndeksi diske kaydetme (Güvenli ASCII geçici klasör kopyalama metoduyla)
    print("İndeks diskte 'index/' klasörüne kaydediliyor...")
    safe_save_faiss(store, INDEX_DIR)
    print("İndeksleme işlemi başarıyla tamamlandı!")


if __name__ == "__main__":
    main()

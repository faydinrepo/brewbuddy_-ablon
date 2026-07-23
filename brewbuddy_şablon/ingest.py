from pathlib import Path
from app.core.config import settings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector

DATA_DIR = Path(__file__).parent / "data"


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

    # 3. Embedding oluşturma ve PostgreSQL pgvector veritabanına kaydetme
    print("Embedding'ler oluşturuluyor ve PostgreSQL (pgvector) veritabanına ekleniyor...")
    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embed_model)
    
    connection_url = settings.database_url.replace("postgresql+asyncpg://", "postgresql+psycopg://")
    
    PGVector.from_documents(
        documents=parcalar,
        embedding=embeddings,
        connection=connection_url,
        collection_name="brewbuddy",
        use_jsonb=True,
    )
    print("İndeksleme işlemi PostgreSQL (pgvector) üzerinde başarıyla tamamlandı!")


if __name__ == "__main__":
    main()

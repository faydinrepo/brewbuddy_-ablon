from pathlib import Path
import tempfile
import shutil
import os
from config import EMBED_MODEL
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS

DATA_DIR = Path(__file__).parent / "data"
INDEX_DIR = Path(__file__).parent / "index"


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
    
    # 1. data/ altındaki tüm markdown belgelerini yükleme
    docs = []
    for f in DATA_DIR.glob("*.md"):
        print(f"Dosya okunuyor: {f.name}")
        docs.extend(TextLoader(str(f), encoding="utf-8").load())
        
    if not docs:
        print("Hata: data/ klasöründe markdown belgesi bulunamadı!")
        return

    # 2. Belgeleri parçalara ayırma (chunking)
    print("Belgeler parçalara bölünüyor...")
    parcalar = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50).split_documents(docs)
    print(f"Toplam {len(parcalar)} adet parça oluşturuldu.")

    # 3. Embedding oluşturma ve FAISS vektör tabanına kaydetme
    print("Embedding'ler oluşturuluyor ve FAISS indeksine ekleniyor...")
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL)
    store = FAISS.from_documents(parcalar, embeddings)
    
    # 4. İndeksi diske kaydetme (Güvenli ASCII geçici klasör kopyalama metoduyla)
    print("İndeks diskte 'index/' klasörüne kaydediliyor...")
    safe_save_faiss(store, INDEX_DIR)
    print("İndeksleme işlemi başarıyla tamamlandı!")


if __name__ == "__main__":
    main()

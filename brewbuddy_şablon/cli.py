"""
BrewBuddy CLI arayüzü
----------------------
docs/tasks/task1.md T2 görevi: terminalden soru sor, rag.py'deki answer() ile cevap al.

Kullanım:
    python cli.py

Kullanıcı "çık" yazınca program sonlanır.
"""
import asyncio
from app.services.rag import answer, safe_load_faiss, INDEX_DIR
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.core.config import settings

async def main():
    # FAISS indeksini başlangıçta bir kez yüklüyoruz
    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embed_model)
    store = safe_load_faiss(INDEX_DIR, embeddings)
    
    gecmis = []
    
    while True:
        soru = input("Soru: ")
        
        # Kullanıcı boş giriş yaparsa (doğrudan Enter'a basarsa) hata almamak için geç
        if not soru.strip():
            continue
            
        if soru.strip().lower() == "çık":
            print("Program sonlandırılıyor...")
            break
        
        res = await answer(soru, store, gecmis=gecmis)
        cevap = res["cevap"]
        gecmis.append((soru, cevap))
        
        print(f"Cevap: {cevap}")
        if res.get("kaynaklar"):
            print("Kaynaklar:")
            for k in res["kaynaklar"]:
                print(f"  — kaynak: {k['kaynak']}")
        print()

if __name__ == "__main__":
    asyncio.run(main())


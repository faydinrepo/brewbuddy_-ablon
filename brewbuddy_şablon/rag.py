"""Tek parça — BrewBuddy destek asistanı: tek LCEL RAG chain. TASKS.md T1'e bak.
data/ altındaki TÜM .md dosyaları bilgi tabanı (kılavuz + sipariş + garanti).
Buraya sen yaz. Agent/tool YOK — sadece retriever | prompt | model | parser."""
# from pathlib import Path
# from config import LLM_MODEL, EMBED_MODEL
# TODO: data/ altındaki tüm .md dosyalarını TextLoader ile yükle (Path(...).glob("*.md"))
# TODO: RecursiveCharacterTextSplitter ile parçala
# TODO: GoogleGenerativeAIEmbeddings + FAISS.from_documents ile vector store (in-memory)
# TODO: retriever + prompt + ChatGoogleGenerativeAI(model=LLM_MODEL) | StrOutputParser  (LCEL)
# TODO: prompt: "Sadece verilen bağlamı kullan. Bağlamda yoksa 'bu bilgi elimde yok' de."

if __name__ == "__main__":
    # verify: bu çıktıları elle kontrol et
    # print(answer("E01 hatası ne demek?"))          -> su haznesi boş
    # print(answer("A123 siparişim nerede?"))         -> kargoda
    # print(answer("SN-1002 garantim geçerli mi?"))   -> süresi dolmuş
    # print(answer("Bitcoin fiyatı kaç?"))            -> bu bilgi elimde yok
    pass

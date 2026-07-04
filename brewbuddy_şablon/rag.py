"""Tek parça — BrewBuddy destek asistanı: tek LCEL RAG chain. TASKS.md T1'e bak.
data/ altındaki TÜM .md dosyaları bilgi tabanı (kılavuz + sipariş + garanti).
Buraya sen yaz. Agent/tool YOK — sadece retriever | prompt | model | parser."""
# from pathlib import Path
# from config import LLM_MODEL, EMBED_MODEL
from pathlib import Path
from config import LLM_MODEL, EMBED_MODEL

# İstenen kütüphanelerin import edilmesi
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough




# TODO: data/ altındaki tüm .md dosyalarını TextLoader ile yükle (Path(...).glob("*.md"))
# TODO: RecursiveCharacterTextSplitter ile parçala
# TODO: GoogleGenerativeAIEmbeddings + FAISS.from_documents ile vector store (in-memory)
# TODO: retriever + prompt + ChatGoogleGenerativeAI(model=LLM_MODEL) | StrOutputParser  (LCEL)
# TODO: prompt: "Sadece verilen bağlamı kullan. Bağlamda yoksa 'bu bilgi elimde yok' de."
# 1. Veriyi yükle: data/ altındaki tüm .md dosyalarını topla
docs = []
for f in Path("data").glob("*.md"):
    loader = TextLoader(str(f), encoding="utf-8")
    docs.extend(loader.load())

# 2. Parçala (chunk): uzun metni ~500 karakterlik parçalara böl
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
parcalar = splitter.split_documents(docs)

# 3. Embed + FAISS: parçaları sayı vektörüne çevirip vector DB'ye koy
embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL)
store = FAISS.from_documents(parcalar, embeddings)

# 4. Retriever: soruya en yakın metni getir parçası
retriever = store.as_retriever()

# 5. Prompt: Şablon oluşturma
prompt = ChatPromptTemplate.from_template(
    "Sadece aşağıdaki bağlamı kullan. Bağlamda yoksa 'bu bilgi elimde yok' de. Bağlam: {context} — Soru: {question}"
)

# 6. Model + chain (LCEL):
model = ChatGoogleGenerativeAI(model=LLM_MODEL)

chain = (
    {"context": retriever, "question": RunnablePassthrough()} 
    | prompt 
    | model 
    | StrOutputParser()
)





    # 7. answer(soru) fonksiyonu: chain'i çağırıp string döndürsün
def answer(soru):
    return chain.invoke(soru)

if __name__ == "__main__":
    # verify: bu çıktıları elle kontrol et
    print(answer("E01 hatası ne demek?"))
    print(answer("A123 siparişim nerede?"))
    print(answer("SN-1002 garantim geçerli mi?"))
    print(answer("Bitcoin fiyatı kaç?"))
    # verify: bu çıktıları elle kontrol et
    # print(answer("E01 hatası ne demek?"))          -> su haznesi boş
    # print(answer("A123 siparişim nerede?"))         -> kargoda
    # print(answer("SN-1002 garantim geçerli mi?"))   -> süresi dolmuş
    # print(answer("Bitcoin fiyatı kaç?"))            -> bu bilgi elimde yok
    pass



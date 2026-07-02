"""Kilitli stack ayarları. .env'i yükler, model adını sabitler."""
from dotenv import load_dotenv

load_dotenv()  # .env -> GOOGLE_API_KEY

LLM_MODEL = "gemini-2.5-flash"       # KİLİTLİ — değiştirme
EMBED_MODEL = "models/embedding-001"  # Gemini embedding

# Kullanım:
#   from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
#   model = ChatGoogleGenerativeAI(model=LLM_MODEL)
#   embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL)

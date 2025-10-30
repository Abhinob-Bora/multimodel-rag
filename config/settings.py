import os
from dotenv import load_dotenv
load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
SERPER_API_KEY   = os.getenv("SERPER_API_KEY")
GROQ_API_KEY     = os.getenv("GROQ_API_KEY")
STORAGE_PATH     = os.getenv("STORAGE_PATH", "./storage")

if not all([DEEPGRAM_API_KEY, PINECONE_API_KEY, SERPER_API_KEY, GROQ_API_KEY]):
    print("⚠️  Warning: Some API keys missing in environment.")


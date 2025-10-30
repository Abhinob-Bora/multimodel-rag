from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from config import settings

app = FastAPI(title="Voice-MM Agentic RAG API")

origins = ["http://localhost:8501", "http://localhost:8502", "http://127.0.0.1:8501", "http://127.0.0.1:8502"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Health(BaseModel):
    status: str = "ok"
    service: str = "api"

@app.get("/healthz", response_model=Health)
def healthz():
    return Health()

@app.get("/config/summary")
def config_summary():
    # Never return raw keys; only presence booleans
    return {
        "deepgram": bool(settings.DEEPGRAM_API_KEY),
        "pinecone": bool(settings.PINECONE_API_KEY),
        "serper":   True,
        "groq":     bool(settings.GROQ_API_KEY),
        "storage_path": settings.STORAGE_PATH,
    }

from apps.api.routes_ingest import router as ingest_router
from apps.api.routes_chat import router as chat_router
from apps.api.routes_voice_stream import router as voice_stream_router
from apps.api.routes_voice import router as voice_router
app.include_router(ingest_router)
app.include_router(chat_router)
app.include_router(voice_stream_router)
app.include_router(voice_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


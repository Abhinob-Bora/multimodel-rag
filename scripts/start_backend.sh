#!/bin/bash
# Start FastAPI backend with real APIs (no mocks)

cd "$(dirname "$0")/.."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Set environment for real APIs
export PINECONE_DISABLED=0
export EMBEDDINGS_BACKEND=st
export SERPER_MOCK=0
export GROQ_MOCK=0
export MOCK_VLM=0
export PYTHONPATH="$(pwd)"

echo "🚀 Starting FastAPI backend with REAL APIs..."
echo "   PINECONE_DISABLED=0 (Real Pinecone)"
echo "   EMBEDDINGS_BACKEND=st (SentenceTransformers)"
echo "   SERPER_MOCK=0 (Real Serper)"
echo "   GROQ_MOCK=0 (Real Groq)"
echo "   MOCK_VLM=0 (Real VLM if transformers installed)"
echo ""
echo "📡 API will be available at: http://localhost:8000"
echo "📚 API docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python -m uvicorn apps.api.main:app --host 0.0.0.0 --port 8000 --reload


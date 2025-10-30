#!/bin/bash
# Start both backend and frontend for Voice-Enabled RAG system

cd "$(dirname "$0")"

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Set environment variables
export PINECONE_DISABLED=0
export EMBEDDINGS_BACKEND=st
export SERPER_MOCK=0
export GROQ_MOCK=0
export MOCK_VLM=0
export DEEPGRAM_MOCK=0
export PYTHONPATH="$(pwd)"

echo "🚀 Starting Voice-Enabled RAG System..."
echo ""
echo "📡 Starting Backend (FastAPI)..."
echo "   http://localhost:8001"
echo ""

# Start backend in background
python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8001 > /tmp/bora_backend.log 2>&1 &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

# Check if backend started successfully
if curl -s http://localhost:8001/healthz > /dev/null; then
    echo "✅ Backend started successfully (PID: $BACKEND_PID)"
else
    echo "❌ Backend failed to start. Check logs: /tmp/bora_backend.log"
    exit 1
fi

echo ""
echo "🎨 Starting Frontend (Streamlit)..."
echo "   http://localhost:8502"
echo ""

# Start frontend
export API_BASE_URL=http://localhost:8001
streamlit run apps/streamlit/Home.py --server.port 8502 &

FRONTEND_PID=$!

# Wait for frontend to start
sleep 3

echo ""
echo "✅ System Started!"
echo ""
echo "📊 Services:"
echo "   Backend:  http://localhost:8001 (PID: $BACKEND_PID)"
echo "   Frontend: http://localhost:8502 (PID: $FRONTEND_PID)"
echo ""
echo "🌐 Open: http://localhost:8502"
echo ""
echo "🛑 To stop: pkill -f 'uvicorn apps.api.main' && pkill -f 'streamlit run'"
echo ""

# Wait for user interrupt
wait $FRONTEND_PID $BACKEND_PID


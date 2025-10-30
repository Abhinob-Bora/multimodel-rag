# ⚡ Quick Start Guide

Get the Voice-Enabled RAG Chatbot running in 3 steps.

## Step 1: Install Dependencies

```bash
# Navigate to project
cd /multiModalRag

# Activate virtual environment
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install all dependencies (if not already done)
pip install -r apps/api/requirements.txt
pip install -r apps/streamlit/requirements.txt
```

## Step 2: Start Backend

**Terminal 1:**

```bash
# Set environment for real APIs
export PINECONE_DISABLED=0 EMBEDDINGS_BACKEND=st SERPER_MOCK=0 GROQ_MOCK=0 MOCK_VLM=0 DEEPGRAM_MOCK=0
export PYTHONPATH=/multiModalRag

# Start FastAPI
python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8001 --reload
```

✅ Backend running at **http://localhost:8001**

## Step 3: Start Frontend

**Terminal 2:**

```bash
source venv/bin/activate
export API_BASE_URL=http://localhost:8001
streamlit run apps/streamlit/Home.py --server.port 8502
```

✅ Frontend running at **http://localhost:8502**

---

## 🎯 Test the System

### 1. Upload a PDF

1. Open http://localhost:8502
2. Upload `test_files/ai_report_2025.pdf`
3. Click "Ingest"
4. Wait for "✅ Ingested 26 pages" message

### 2. Chat with Documents

1. Go to **Chat** page
2. Enter: "Summarize the AI industry trends from this report"
3. Enable web search (optional)
4. Click send
5. View answer with citations

### 3. Try Voice Input

1. Go to **Voice** page
2. Click microphone button
3. Speak your question
4. Review transcription
5. Click "Send to Chat"

### 4. Check Ops Dashboard

1. Go to **Ops** page
2. View recent requests
3. See latency charts
4. Check corpus info (90 chunks)

---

## 🔥 One-Command Start (Advanced)

Create `start.sh`:

```bash
#!/bin/bash
export PINECONE_DISABLED=0 EMBEDDINGS_BACKEND=st SERPER_MOCK=0 GROQ_MOCK=0 MOCK_VLM=0 DEEPGRAM_MOCK=0
export PYTHONPATH=/multiModalRag

# Terminal 1: Backend
python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8001 &
BACKEND_PID=$!

sleep 3

# Terminal 2: Frontend  
export API_BASE_URL=http://localhost:8001
streamlit run apps/streamlit/Home.py --server.port 8502 &
FRONTEND_PID=$!

echo "✅ Backend PID: $BACKEND_PID"
echo "✅ Frontend PID: $FRONTEND_PID"
echo "🌐 Open: http://localhost:8502"
```

---

## 🛑 Stop Services

```bash
# Stop backend
pkill -f "uvicorn apps.api.main"

# Stop frontend
pkill -f "streamlit run"

# Or use PIDs
kill <BACKEND_PID>
kill <FRONTEND_PID>
```

---

## ✅ Verification

Test that everything is working:

```bash
# Test backend
curl http://localhost:8001/healthz
# Expected: {"status":"ok","service":"api"}

# Test frontend
curl http://localhost:8502
# Expected: HTML page
```

---

## 📊 Quick Links

- **Home**: http://localhost:8502
- **Chat**: http://localhost:8502/Chat
- **Voice**: http://localhost:8502/Voice
- **Ops Dashboard**: http://localhost:8502/Ops
- **API Docs**: http://localhost:8001/docs

---

## 🐛 Common Issues

**Port already in use:**
```bash
# Find process
lsof -i :8001  # or :8502
# Kill it
kill -9 <PID>
```

**Can't import modules:**
```bash
export PYTHONPATH=/multiModalRag
```

**Missing API keys:**
```bash
# Check .env file exists
cat .env
# Should have all API keys
```

---

That's it! You're ready to go. 🚀

For detailed documentation, see [README.md](README.md)


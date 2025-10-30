# Voice-Enabled, Multi-Modal, Agentic RAG Chatbot

A production-ready RAG system with voice input, hybrid retrieval (BM25 + GraphRAG + Vector), and comprehensive observability.

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Docker & Docker Compose (optional)
- API Keys: Deepgram, Pinecone, Serper, Groq

### 1. Environment Setup

```bash
# Clone/navigate to project
cd /multiModalRag

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r apps/api/requirements.txt
pip install -r apps/streamlit/requirements.txt
pip install -r requirements.txt

# Configure API keys
cp .env.template .env
# Edit .env with your API keys
```

### 2. Start Backend (FastAPI)

**Option A: Direct Python**

```bash
# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Set environment variables
export PINECONE_DISABLED=0
export EMBEDDINGS_BACKEND=st
export SERPER_MOCK=0
export GROQ_MOCK=0
export MOCK_VLM=0
export DEEPGRAM_MOCK=0  # Set to 1 for testing without real API calls
export PYTHONPATH=/multiModalRag

# Start API server
python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8001 --reload
```

**Option B: Helper Script**

```bash
./scripts/start_backend.sh
```

The API will be available at: **http://localhost:8001**

**Verify Backend:**
```bash
curl http://localhost:8001/healthz
# Should return: {"status":"ok","service":"api"}
```

### 3. Start Frontend (Streamlit)

**Option A: Direct Python**

```bash
# Activate virtual environment (in a new terminal)
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Set API URL
export API_BASE_URL=http://localhost:8001

# Start Streamlit
streamlit run apps/streamlit/Home.py --server.port 8502
```

**Option B: Helper Script**

```bash
./scripts/start_streamlit.sh
```

The frontend will be available at: **http://localhost:8502**

### 4. Using Docker Compose (Alternative)

```bash
# Start both services
docker compose up

# Or start individually
docker compose up api
docker compose up streamlit
```

Access at:
- Frontend: http://localhost:8501
- Backend: http://localhost:8000

---

## 📚 Application Pages

Once Streamlit is running, you'll have access to:

### 1. **Home** - PDF Upload & Ingest
- Upload PDF documents
- View ingestion status
- See page thumbnails
- **URL**: http://localhost:8502

### 2. **Chat** - Document Q&A
- Ask questions about uploaded documents
- Toggle web search integration
- View answers with citations
- See reasoning path (hybrid retrieval sources)
- **URL**: http://localhost:8502/Chat

### 3. **Voice** - Voice Input
- Record audio queries
- Real-time speech-to-text transcription
- Send voice queries to chat
- **URL**: http://localhost:8502/Voice

### 4. **Ops** - System Monitoring
- View recent requests
- Latency charts
- Evaluation results
- Corpus information
- **URL**: http://localhost:8502/Ops

---

## 🔧 Environment Variables

### API Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PINECONE_DISABLED` | `0` | Set to `1` to use mock Pinecone |
| `EMBEDDINGS_BACKEND` | `st` | Use `st` for SentenceTransformers, `local` for hash-based |
| `SERPER_MOCK` | `0` | Set to `1` to disable web search |
| `GROQ_MOCK` | `0` | Set to `1` to use mock LLM responses |
| `MOCK_VLM` | `0` | Set to `1` to use mock image captioning |
| `DEEPGRAM_MOCK` | `0` | Set to `1` to use mock speech recognition |

### API Keys (Required for Production)

```bash
DEEPGRAM_API_KEY=
PINECONE_API_KEY=
SERPER_API_KEY=
GROQ_API_KEY=
```

---

## 🧪 Testing

### Run Unit Tests

```bash
# All tests
pytest

# Specific test suite
pytest apps/api/tests/
pytest apps/api/retrieval/tests/

# With coverage
pytest --cov=apps/api
```

### Run Integration Tests

```bash
# Start backend first, then:
python integration_tests/full_system_test.py
```

### Run Evaluation Harness

```bash
# Ensure backend is running, then:
python evaluation/eval_runner.py

# Results saved to:
# - storage/metrics/eval_results.json
# - reports/phase_7_eval.md
```

---

## 📊 Features

### Hybrid Retrieval
- **BM25**: Keyword-based lexical search
- **GraphRAG**: Entity relationship reasoning
- **Vector**: Semantic similarity with Pinecone
- **Fusion**: Weighted combination (Vector 50%, BM25 30%, Graph 20%)

### Multimodal Support
- PDF text extraction and chunking
- Image extraction and VLM captioning
- Image embeddings for visual queries
- Page thumbnail rendering

### Voice Integration
- Real-time speech-to-text (Deepgram)
- WebSocket streaming support
- REST API fallback
- Voice → transcription → chat pipeline

### Observability
- Request/response tracing
- Per-operation latency metrics
- Citation precision/recall tracking
- LLM judge for answer quality
- Ops dashboard for monitoring

---

## 🐛 Troubleshooting

### Backend Won't Start

```bash
# Check port availability
lsof -i :8001

# Check logs
tail -f /tmp/bora_api.log

# Verify environment
python -c "from config import settings; print(settings.PINECONE_API_KEY)"
```

### Streamlit Can't Connect to Backend

```bash
# Verify API_BASE_URL
echo $API_BASE_URL

# Should be: http://localhost:8001

# Test backend directly
curl http://localhost:8001/healthz
```

### PDF Upload Fails

- Check file size (< 200MB)
- Verify PDF is not password-protected
- Check backend logs for errors
- Ensure Pinecone API key is valid

### Chat Returns No Results

- Verify PDF was successfully ingested (check Ops dashboard)
- Check corpus file exists: `storage/text_chunks.json`
- Run evaluation to test retrieval: `python evaluation/eval_runner.py`

### Voice Transcription Issues

- Ensure microphone permissions granted in browser
- Check Deepgram API key is valid
- Try mock mode: `export DEEPGRAM_MOCK=1`
- Test REST endpoint: `curl -X POST http://localhost:8001/transcribe`

---

## 📁 Project Structure

```
bora/
├── apps/
│   ├── api/                 # FastAPI backend
│   │   ├── routes_*.py     # API endpoints
│   │   ├── ingest_utils.py # PDF processing
│   │   ├── clients_llm.py  # LLM integration
│   │   ├── obs/            # Observability
│   │   ├── retrieval/      # Hybrid retrieval
│   │   └── tests/          # Backend tests
│   └── streamlit/          # Frontend
│       ├── Home.py         # Main page
│       ├── pages/
│       │   ├── Chat.py     # Chat interface
│       │   ├── Voice.py    # Voice input
│       │   └── Ops.py      # Dashboard
│       └── tests/          # Frontend tests
├── evaluation/             # Evaluation harness
├── integration_tests/      # E2E tests
├── hooks/                  # Phase automation
├── reports/                # Phase reports
├── storage/                # Data storage
│   ├── pages/             # PDF page images
│   ├── metrics/           # Metrics logs
│   └── text_chunks.json   # Corpus
└── config/                # Configuration
```

---

## 🚢 Deployment

### Production Considerations

1. **Use real APIs** (set all `MOCK_*` variables to `0`)
2. **Configure CORS** properly in `apps/api/main.py`
3. **Add rate limiting** for API endpoints
4. **Enable authentication** for admin features
5. **Monitor metrics** via Ops dashboard
6. **Set up logging** to external service
7. **Configure backups** for Pinecone data

### Docker Deployment

```bash
# Build images
docker compose build

# Run with production env
docker compose -f docker-compose.yml up -d
```

---

## 📖 API Documentation

Once backend is running:
- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

### Key Endpoints

- `GET /healthz` - Health check
- `GET /config/summary` - Configuration summary
- `POST /ingest` - Upload and ingest PDF
- `GET /page-image` - Get PDF page image
- `POST /chat` - Query documents
- `POST /transcribe` - Transcribe audio (REST)
- `WS /transcribe-stream` - Real-time transcription (WebSocket)

---

## 🎓 Learning Resources

- [Hybrid RAG Architecture](docs/hybrid_rag.md)
- [Voice Integration Guide](docs/voice_integration.md)
- [Evaluation Framework](docs/evaluation.md)
- [Observability Guide](docs/observability.md)

---

## 📝 License

MIT License

---

## 👥 Support

For issues, questions, or contributions, please open an issue or contact the development team.


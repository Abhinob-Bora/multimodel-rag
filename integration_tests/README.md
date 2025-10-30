# Integration Tests

## Phase 4.5: Full System Integration Test

This directory contains integration tests for the complete RAG system with real APIs.

### Prerequisites

1. **Environment Setup**
   - Ensure `.env` file exists with all API keys (copy from `.env.template`)
   - Install dependencies: `pip install sentence-transformers pinecone-client`

2. **Start API Server**
   
   Option A: Using Docker
   ```bash
   docker compose up api
   ```
   
   Option B: Direct Python
   ```bash
   export PINECONE_DISABLED=0
   export EMBEDDINGS_BACKEND=st
   export SERPER_MOCK=0
   export GROQ_MOCK=0
   export MOCK_VLM=0
   python -m uvicorn apps.api.main:app --host 0.0.0.0 --port 8000
   ```

3. **Run Integration Test**
   ```bash
   export PINECONE_DISABLED=0
   export EMBEDDINGS_BACKEND=st
   export SERPER_MOCK=0
   export GROQ_MOCK=0
   export MOCK_VLM=0
   python integration_tests/full_system_test.py
   ```

### What It Tests

- ✅ API health endpoints
- ✅ Configuration validation
- ✅ Real PDF ingestion with SentenceTransformers embeddings
- ✅ Real Pinecone vector storage and retrieval
- ✅ Real Groq LLM chat responses
- ✅ Real Serper web search integration
- ✅ Citation generation (PDF + web + images)
- ✅ End-to-end query → answer → citations flow

### Expected Output

- All API calls return HTTP 200
- Pinecone responses show `"mock": false`
- Chat answers are coherent and non-empty
- Citations include PDF pages, images, and web URLs
- System processes actual PDF files successfully


# 🚀 Quick Start Guide for Manual UAT

Follow these steps to quickly test your RAG system end-to-end.

## Prerequisites

1. Copy `.env.template` to `.env` (ensure API keys are set)
2. Install dependencies: `pip install sentence-transformers pinecone-client`

## Step 1: Start Backend (Terminal 1)

```bash
cd /multiModalRag
./scripts/start_backend.sh
```

**OR manually:**
```bash
source venv/bin/activate
export PINECONE_DISABLED=0 EMBEDDINGS_BACKEND=st SERPER_MOCK=0 GROQ_MOCK=0 MOCK_VLM=0
python -m uvicorn apps.api.main:app --host 0.0.0.0 --port 8000
```

Wait for: `INFO:     Application startup complete.`

## Step 2: Verify Backend

In a new terminal:
```bash
./scripts/quick_test.sh
```

Should show: ✅ API is running, ✅ All API keys configured

## Step 3: Start Streamlit (Terminal 2)

```bash
cd /multiModalRag
./scripts/start_streamlit.sh
```

**OR manually:**
```bash
source venv/bin/activate
export API_BASE_URL=http://localhost:8000
streamlit run apps/streamlit/Home.py
```

Open: **[http://localhost:8501](http://localhost:8501)**

## Step 4: Test the System

1. **Upload PDF:** Use `test_files/ai_report_2025.pdf`
2. **Chat Queries:** Try the 6 test queries from `UAT_MANUAL.md`
3. **Verify Citations:** Check PDF pages, images, and web links appear

## Step 5: Fill Out Report

Use `UAT_REPORT_TEMPLATE.md` to document your findings.

---

**For detailed instructions, see:** `UAT_MANUAL.md`  
**For report template, see:** `UAT_REPORT_TEMPLATE.md`


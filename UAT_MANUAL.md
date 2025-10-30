# 🧪 Manual System Verification (UAT Mode)

**Phase:** 4.5 User Acceptance Testing  
**Purpose:** Validate the complete RAG system with real APIs and live data  
**Test Document:** `test_files/ai_report_2025.pdf`

---

## 📋 Prerequisites

Before starting, ensure:

- ✅ All API keys are in `.env` file (copy from `.env.template`)
- ✅ Dependencies installed: `sentence-transformers`, `pinecone-client`, `requests`
- ✅ Test PDF exists: `test_files/ai_report_2025.pdf`
- ✅ Ports 8000 and 8501 are available

---

## 🚀 Step 1: Start Backend API

Open **Terminal 1**:

```bash
cd /multiModalRag
source venv/bin/activate

# Set environment for real APIs (NO MOCKS)
export PINECONE_DISABLED=0
export EMBEDDINGS_BACKEND=st
export SERPER_MOCK=0
export GROQ_MOCK=0
export MOCK_VLM=0
export PYTHONPATH=/multiModalRag

# Start FastAPI server
python -m uvicorn apps.api.main:app --host 0.0.0.0 --port 8000 --reload
```

**✅ Validation:**
- Wait for: `INFO:     Application startup complete.`
- In another terminal, test:
  ```bash
  curl http://localhost:8000/healthz
  ```
- Expected: `{"status":"ok","service":"api"}`

---

## 🎨 Step 2: Start Streamlit Frontend

Open **Terminal 2**:

```bash
cd /multiModalRag
source venv/bin/activate

export API_BASE_URL=http://localhost:8000

streamlit run apps/streamlit/Home.py --server.port 8501
```

**✅ Validation:**
- Open browser: **[http://localhost:8501](http://localhost:8501)**
- Should see: "✅ Backend Connected" in the sidebar
- Click "Check backend" button → confirms connection

---

## 📄 Step 3: Upload Test PDF

**In Streamlit UI:**

1. Go to **Upload & Ingest PDF** section
2. Click **"Choose a PDF"** button
3. Select: `/multiModalRag/test_files/ai_report_2025.pdf`
4. Click **"Ingest"** button
5. Wait for processing (may take 30-60 seconds)

**✅ Expected Results:**
- Success message: `"✅ Ingested N pages as doc_id=ai_report_2025"`
- First 3 page thumbnails appear below
- Check Terminal 1 (API logs) - should show:
  - `"mock": false` in Pinecone responses
  - Vector counts for text and image namespaces
  - Processing messages

**⚠️ Troubleshooting:**
- If upload fails, check Terminal 1 for errors
- Verify PDF file exists and is readable
- Check Pinecone API key is valid

---

## 💬 Step 4: Test Chat Queries

Switch to **Chat tab** (or navigate to Chat page)

### Test Query Set

Try these queries in order:

#### Query 1: General Summary
```
Summarize the AI industry trends from this report.
```

**✅ Expected:**
- Non-empty coherent answer (3-5 sentences)
- Citations include PDF pages from the report
- If web search enabled: Web citations with URLs
- Response time: ~5-15 seconds

#### Query 2: Web + Local Fusion
```
Compare the report's predictions with current 2025 news on generative AI.
```

**✅ Expected:**
- Answer references both PDF content AND web sources
- Citations show:
  - PDF citations (pages from report)
  - Web citations (URLs from Serper)
- Answer demonstrates fusion of local + web knowledge

#### Query 3: Figure Understanding
```
What does figure 2 represent in the AI Report?
```
**OR**
```
Describe any charts or figures in the document.
```

**✅ Expected:**
- Answer mentions visual content
- Citations include `"kind": "pdf-image"` entries
- Image preview thumbnails appear below answer
- Captions visible: `"[Figure p.X]: caption text"`

#### Query 4: Specific Section
```
What does the report say about foundation model regulation?
```

**✅ Expected:**
- Focused answer referencing specific report sections
- PDF citations point to relevant page numbers
- Citations are contextually relevant to query

#### Query 5: Cross-Reference
```
How does the report's data align with OpenAI's current strategy?
```

**✅ Expected:**
- Combines PDF insights with web information about OpenAI
- Multiple citation types (PDF + Web)
- Demonstrates hybrid retrieval working

#### Query 6: Multimodal Query
```
Show me any visualizations or charts about market growth.
```

**✅ Expected:**
- Image citations appear prominently
- Page thumbnails show relevant figures
- Captions explain visual content

---

## 🎤 Step 5: Voice Input (Optional)

If Voice tab/page exists:

1. Navigate to Voice input page
2. Click **"Start Recording"** or use microphone button
3. Speak clearly: `"What are the main conclusions of this report?"`
4. Record for 3-5 seconds
5. Click **"Stop Recording"** or **"Transcribe"**

**✅ Expected:**
- Transcription appears in text box (via Deepgram)
- Text matches your spoken words
6. Click **"Send to Chat"** or similar button

**✅ Expected:**
- Same chat flow as text queries
- Answer and citations appear normally
- Voice → Text → RAG → Answer pipeline works

**⚠️ Note:** Deepgram is free-tier, so keep recordings short for testing.

---

## 📊 Step 6: Verify API Logs

**In Terminal 1 (API logs), check for:**

✅ **Real API Calls:**
- Groq API: `POST https://api.groq.com/openai/v1/chat/completions` (200 OK)
- Serper API: `POST https://google.serper.dev/search` (200 OK)
- Pinecone: Successful upsert/query operations
- NO `"mock": true` flags in responses

✅ **SentenceTransformers:**
- Model loading: `Loading sentence-transformers/all-MiniLM-L6-v2`
- Embedding generation messages

✅ **Citations:**
- Citation parsing working
- Metadata extraction from Pinecone

---

## 🗄️ Step 7: Storage Verification

Check storage directory:

```bash
ls -lh storage/
ls -lh storage/pages/
ls -lh storage/mock_pinecone/  # Should be EMPTY if using real Pinecone
```

**✅ Expected:**
- `storage/pages/ai_report_2025/` contains PNG files (p1.png, p2.png, ...)
- `storage/web_cache/` may contain cached Serper results
- `storage/uploads/` contains uploaded PDF files
- `storage/mock_pinecone/` should be empty (not used with real APIs)

---

## 📝 Step 8: Generate UAT Report

Fill out the report template (created below) with your findings.

---

## ✅ Success Criteria Checklist

Complete validation requires all of the following:

- [ ] Backend API starts successfully (`/healthz` returns 200)
- [ ] Streamlit connects to backend
- [ ] PDF upload succeeds and shows page count
- [ ] Pinecone vectors inserted (check API logs: `"mock": false`)
- [ ] Chat queries return coherent answers
- [ ] Citations appear for PDF sources
- [ ] Web search integration works (Serper)
- [ ] Image citations show thumbnails when queried
- [ ] No mock flags in API responses
- [ ] Response times reasonable (< 30 seconds per query)
- [ ] Voice input works (if tested)
- [ ] Storage directories populated correctly

---

## 🐛 Common Issues & Troubleshooting

| Issue | Solution |
|-------|----------|
| API won't start | Check port 8000 not in use: `lsof -i :8000` |
| Streamlit can't connect | Verify `API_BASE_URL=http://localhost:8000` |
| Embeddings fail | Ensure `sentence-transformers` installed |
| Pinecone errors | Verify API key in `.env` is correct |
| Groq errors | Check API key and rate limits |
| No citations | Verify Pinecone vectors were inserted |
| Images not showing | Check `/page-image` endpoint works |

---

## 📈 Performance Benchmarks

Expected timing (approximate):

- PDF Upload: 30-60 seconds (depends on PDF size)
- Embedding Generation: 1-5 seconds per page
- Pinecone Upsert: 2-10 seconds (depends on vector count)
- Chat Query: 5-15 seconds (Groq + Serper + Pinecone)
- Image Citation: < 1 second (served from disk)

---

**Once complete, fill out the UAT report template and return it for next phase planning.**


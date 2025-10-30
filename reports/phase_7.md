# Phase 7: Reporting, Validation & Observability — completed

**Status:** ✅ Completed

**Tests:** 21 passed, 0 failed (including 3 new observability tests)

**Artifacts:**
- `apps/api/obs/tracing.py` - Latency tracing and metrics collection
- `apps/api/routes_ingest.py` - Updated with tracing instrumentation
- `apps/api/routes_chat.py` - Updated with tracing and metrics
- `apps/api/ingest_utils.py` - Added corpus logging for BM25/Graph
- `evaluation/cases.yaml` - Evaluation test cases
- `evaluation/llm_judge.py` - LLM-based answer quality judge
- `evaluation/eval_runner.py` - Automated evaluation harness
- `apps/streamlit/pages/Ops.py` - Ops dashboard for monitoring

**Key Features:**
- ✅ **Latency tracing** - Per-request timing for all operations
- ✅ **Citation metrics** - Precision/recall tracking for citations
- ✅ **LLM judge** - Automated answer quality scoring
- ✅ **Ops dashboard** - Streamlit dashboard for monitoring
- ✅ **Eval harness** - YAML-based test cases with automated evaluation

**Implementation Details:**

### Observability Components

1. **Tracing Module** (`apps/api/obs/tracing.py`):
   - `Span` class for timing individual operations
   - `Trace` class for request-level tracing
   - Writes to `storage/metrics/metrics.jsonl` (JSONL format)
   - Tracks: total, parse_pdf, render_pages, embed_text, image_pass, retrieve, llm, web_search

2. **Metrics Collection**:
   - Per-request timing breakdown
   - Metadata: doc_id, pages, text_vecs, img_vecs, answer_tokens, citations_count
   - Persistent storage in JSONL format for easy querying

3. **Corpus Logging** (`apps/api/ingest_utils.py`):
   - Added `_append_corpus()` function
   - Logs every text chunk to `storage/text_chunks.json`
   - Enables BM25 and GraphRAG retrieval on ingest

### Evaluation Harness

4. **LLM Judge** (`evaluation/llm_judge.py`):
   - Heuristic scoring (length, citations)
   - Real Groq API judge for factuality & completeness
   - Fallback to heuristic when API unavailable
   - Returns score (0-1) and explanation

5. **Evaluation Runner** (`evaluation/eval_runner.py`):
   - Reads YAML test cases
   - Runs each case against `/chat` endpoint
   - Collects metrics: latency, answer_len, citations, precision, recall, judge score
   - Generates JSON results and markdown report

6. **Test Cases** (`evaluation/cases.yaml`):
   - Suite: "ai_report_smoke"
   - 3 test cases covering summary, figures, and web comparison
   - Configurable: allow_web, doc_id, must_include words

### Ops Dashboard

7. **Streamlit Dashboard** (`apps/streamlit/pages/Ops.py`):
   - Recent requests table (last 50)
   - Latency charts for retrieve and LLM operations
   - Evaluation results summary with averages
   - Corpus info display
   - Visual metrics for quality monitoring

**Metrics Collected:**

**Per Request:**
- Total latency (ms)
- Parse PDF time
- Render pages time
- Embed text time
- Image processing time
- Retrieval time
- LLM generation time
- Web search time

**Per Answer:**
- Answer token count
- Citation count
- Reasoning path
- Citation precision/recall

**Evaluation Metrics:**
- Judge score (0-1)
- Must-include word matching
- Latency per query

**Dependencies Added:**
- `pyyaml==6.0.2` - YAML config parsing
- `pandas==2.2.2` - Data analysis and visualization

**Configuration:**
- Metrics file: `./storage/metrics/metrics.jsonl`
- Eval results: `./storage/metrics/eval_results.json`
- Eval report: `reports/phase_7_eval.md`
- Corpus file: `./storage/text_chunks.json`

**Usage:**

### Running Evaluation

```bash
python evaluation/eval_runner.py
```

Outputs:
- JSON results to `storage/metrics/eval_results.json`
- Markdown report to `reports/phase_7_eval.md`

### Viewing Dashboard

Navigate to `http://localhost:8502/Ops` in Streamlit

### Metrics Collection

Automatic on every API request to `/ingest` and `/chat`

**Pending:** None - All Phase 7 tasks completed

**Next:** Phase 8 - Final deployment hardening (Docker, healthchecks, rate limits)

**Notes:** 
Phase 7 successfully adds comprehensive observability to the system. Every request now generates traceable metrics, and the evaluation harness provides automated quality assurance. The Ops dashboard gives real-time visibility into system performance and answer quality.

All 21 tests passing. The system now has:
- **Latency visibility** - Know exactly where time is spent
- **Quality tracking** - LLM judge scores answer quality
- **Citation validation** - Precision/recall metrics
- **Automated evaluation** - Repeatable test suite
- **Production-ready monitoring** - Ops dashboard for ongoing health checks

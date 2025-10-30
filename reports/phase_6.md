# Phase 6: Optional: BM25 + GraphRAG — completed

**Status:** ✅ Completed

**Tests:** 18 passed, 0 failed (including 5 new hybrid retrieval tests)

**Artifacts:**
- `apps/api/retrieval/bm25_retriever.py` - BM25 lexical retrieval
- `apps/api/retrieval/graph_builder.py` - GraphRAG entity graph reasoning
- `apps/api/retrieval/hybrid_retriever.py` - Hybrid fusion of all three retrievers
- `apps/api/routes_chat.py` - Updated chat endpoint with reasoning path
- `apps/api/retrieval/tests/test_hybrid_retriever.py` - Comprehensive test coverage

**Key Features:**
- ✅ **BM25 keyword retrieval** - Keyword-based lexical search using BM25Okapi
- ✅ **GraphRAG reasoning graph** - Entity-based structural reasoning with NetworkX
- ✅ **Hybrid vector fusion** - Weighted combination of BM25, Graph, and Vector retrievers
- ✅ **Explainable reasoning path** - `reasoning_path` field showing retrieval sources and scores

**Implementation Details:**

### Core Components

1. **BM25Retriever** (`apps/api/retrieval/bm25_retriever.py`):
   - Uses `rank-bm25` library for keyword-based retrieval
   - Reads from `storage/text_chunks.json` corpus
   - Returns top-K chunks with BM25 scores
   - Handles missing corpus gracefully

2. **GraphRAG** (`apps/api/retrieval/graph_builder.py`):
   - Builds entity graph using NetworkX
   - Extracts entities using simple regex pattern (capitalized words)
   - Links entities to text chunks
   - Query method finds chunks connected to query entities
   - Can export graph to JSON for visualization

3. **HybridRetriever** (`apps/api/retrieval/hybrid_retriever.py`):
   - Combines all three retrieval methods
   - Normalizes scores from different retrievers
   - Weighted fusion: Vector (0.5), BM25 (0.3), Graph (0.2)
   - Returns top-K results sorted by fusion score
   - Maintains explainability through reasoning path

4. **Updated /chat Endpoint** (`apps/api/routes_chat.py`):
   - Now uses `HybridRetriever` for text retrieval
   - Extracts `reasoning_path` showing retrieval sources
   - Response includes new `reasoning_path` field
   - Maintains backward compatibility with existing tests

### Fusion Strategy

The hybrid retriever uses weighted fusion:
- **Vector (0.5)**: Semantic similarity via Pinecone embeddings
- **BM25 (0.3)**: Keyword matching for precision
- **Graph (0.2)**: Entity relationships for structural reasoning

Results are normalized and combined to produce a unified ranking.

### Testing

5. **Test Suite** (`apps/api/retrieval/tests/test_hybrid_retriever.py`):
   - `test_bm25_retriever`: Tests keyword retrieval
   - `test_graph_retriever`: Tests entity graph construction
   - `test_hybrid_retriever_pipeline`: Tests complete hybrid system
   - `test_hybrid_retriever_empty_query`: Graceful handling of empty queries
   - `test_hybrid_retriever_no_corpus`: Handles missing corpus

**Dependencies Added:**
- `rank-bm25==0.2.2` - BM25 lexical retrieval
- `networkx==3.2.1` - Graph data structure and algorithms

**Configuration:**
- Corpus path: `./storage/text_chunks.json` (optional)
- Graph storage: `./storage/graph/graph.json` (for visualization)
- Fusion weights: Vector (0.5), BM25 (0.3), Graph (0.2)

**Features:**

### Explainability

Every chat response now includes a `reasoning_path` field that shows:
- Which retriever found each chunk (vector, bm25, or graph)
- The chunk ID
- The fusion score

Example reasoning path:
```json
[
  "vector:ai_report_2025_p1_c1:0.42",
  "bm25:ai_report_2025_p2_c3:0.38",
  "graph:ai_report_2025_p3_c1:0.35"
]
```

### Offline Compatibility

The system works in offline mode:
- BM25 requires only text corpus (no API calls)
- GraphRAG builds locally with NetworkX
- Vector retrieval falls back to mock mode when Pinecone disabled

### Graph Visualization

Graph can be exported for visualization:
- Format: NetworkX node-link JSON
- Location: `./storage/graph/graph.json`
- Can be visualized with PyVis or other graph tools

**Pending:** None - All Phase 6 tasks completed

**Next:** Phase 7 - Observability & Evaluation Harness

**Notes:** 
Phase 6 successfully transforms the system from reactive RAG to adaptive reasoning with explainable cognition. The hybrid approach combines:
- **Keyword precision** (BM25)
- **Semantic recall** (Vector embeddings)
- **Relational structure** (GraphRAG)

All 18 tests passing. The system now provides transparent answers with visible reasoning traces, forming the basis for auditability and future reinforcement learning.

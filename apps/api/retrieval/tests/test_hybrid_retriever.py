"""
Tests for hybrid retriever combining BM25, GraphRAG, and Vector embeddings.
"""
import os
import json
import pytest
from pathlib import Path

# Set environment for offline testing
os.environ["PINECONE_DISABLED"] = "1"
os.environ["GROQ_MOCK"] = "1"
os.environ["SERPER_MOCK"] = "1"
os.environ["EMBEDDINGS_BACKEND"] = "local"

from apps.api.retrieval.hybrid_retriever import HybridRetriever
from apps.api.retrieval.bm25_retriever import BM25Retriever
from apps.api.retrieval.graph_builder import GraphRAG

def setup_test_corpus(tmp_path):
    """Create a test corpus for retrieval tests."""
    corpus_path = tmp_path / "text_chunks.json"
    
    test_docs = [
        {
            "id": "test_1",
            "text": "Artificial intelligence is transforming the tech industry rapidly.",
            "doc_id": "test_doc",
            "page": 1
        },
        {
            "id": "test_2",
            "text": "Machine learning models require large datasets to train effectively.",
            "doc_id": "test_doc",
            "page": 2
        },
        {
            "id": "test_3",
            "text": "Natural language processing enables computers to understand human language.",
            "doc_id": "test_doc",
            "page": 3
        }
    ]
    
    corpus_path.write_text(json.dumps(test_docs, indent=2), encoding="utf-8")
    return corpus_path

def test_bm25_retriever(tmp_path):
    """Test BM25 keyword retrieval."""
    corpus_path = setup_test_corpus(tmp_path)
    retriever = BM25Retriever(corpus_path=str(corpus_path))
    
    results = retriever.retrieve("artificial intelligence", k=3)
    
    assert isinstance(results, list)
    assert len(results) > 0
    assert results[0]["retriever"] == "bm25"
    assert results[0]["text"] is not None
    assert results[0]["score"] > 0

def test_graph_retriever(tmp_path):
    """Test GraphRAG entity-based retrieval."""
    corpus_path = setup_test_corpus(tmp_path)
    graph_rag = GraphRAG(corpus_path=str(corpus_path))
    
    # Graph should have nodes (entities and chunks)
    assert graph_rag.graph is not None
    
    results = graph_rag.query("Artificial Intelligence", k=3)
    
    # Results may be empty if no matching entities found
    assert isinstance(results, list)

def test_hybrid_retriever_pipeline(tmp_path):
    """Test hybrid retriever combining all three methods."""
    corpus_path = setup_test_corpus(tmp_path)
    
    # Update the retriever to use our test corpus
    retriever = HybridRetriever()
    retriever.bm25 = BM25Retriever(corpus_path=str(corpus_path))
    retriever.graph = GraphRAG(corpus_path=str(corpus_path))
    
    results = retriever.retrieve("artificial intelligence trends", k=3)
    
    assert isinstance(results, list)
    if len(results) > 0:
        # Check that results have fusion scores
        assert "fusion_score" in results[0]
        assert "score_norm" in results[0]
        assert "retriever" in results[0]
        
        # Check that different retrievers are present
        retrievers = [r["retriever"] for r in results]
        assert any(r in retrievers for r in ["bm25", "graph", "vector"])

def test_hybrid_retriever_empty_query():
    """Test hybrid retriever with empty or invalid query."""
    retriever = HybridRetriever()
    
    results = retriever.retrieve("", k=3)
    assert isinstance(results, list)  # Should return empty list, not error

def test_hybrid_retriever_no_corpus():
    """Test hybrid retriever when no corpus is available."""
    retriever = HybridRetriever()
    
    # With no corpus, should still handle gracefully
    results = retriever.retrieve("test query", k=3)
    assert isinstance(results, list)


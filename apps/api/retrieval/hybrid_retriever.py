"""
Hybrid retriever combining BM25, GraphRAG, and Vector embeddings.
"""
import numpy as np
from typing import List, Dict
from apps.api.retrieval.bm25_retriever import BM25Retriever
from apps.api.retrieval.graph_builder import GraphRAG
from apps.api.ingest_utils import PineconeAdapter, EmbeddingsAdapter

class HybridRetriever:
    """
    Combines BM25 (lexical), GraphRAG (entity), and Pinecone (vector) retrievers
    using weighted fusion.
    """
    def __init__(self):
        self.bm25 = BM25Retriever()
        self.graph = GraphRAG()
        self.embedder = EmbeddingsAdapter()
        
        # Initialize Pinecone adapter (will be mocked if disabled)
        os_ref = __import__('os')
        dim = 384
        if os_ref.getenv("EMBEDDINGS_BACKEND") == "st":
            # SentenceTransformers dimension
            dim = 384
        self.pine = PineconeAdapter(dim=dim)
    
    def retrieve(self, query: str, k: int = 5, doc_id: str = None) -> List[Dict]:
        """Retrieve chunks using hybrid fusion of all three retrievers."""
        # Get vector embeddings from Pinecone
        vector_hits = []
        try:
            from apps.api.routes_chat import retrieve_local_chunks
            vector_hits = retrieve_local_chunks(
                query,
                self.embedder,
                self.pine,
                top_k=k,
                doc_id=doc_id
            )
            # Add retriever tag
            for hit in vector_hits:
                hit["retriever"] = "vector"
        except Exception as e:
            print(f"⚠️  Vector retrieval error: {e}")
        
        # Get BM25 hits
        bm25_hits = self.bm25.retrieve(query, k=k)
        
        # Get graph hits
        graph_hits = self.graph.query(query, k=k)
        
        # Combine all hits
        all_hits = []
        
        for hit in vector_hits:
            hit["retriever"] = "vector"
            all_hits.append(hit)
        
        for hit in bm25_hits:
            hit["retriever"] = "bm25"
            all_hits.append(hit)
        
        for hit in graph_hits:
            hit["retriever"] = "graph"
            all_hits.append(hit)
        
        if not all_hits:
            return []
        
        # Normalize scores (all to [0, 1])
        max_score = max(hit.get("score", 1e-6) for hit in all_hits)
        if max_score > 0:
            for hit in all_hits:
                hit["score_norm"] = hit.get("score", 0) / max_score
        else:
            for hit in all_hits:
                hit["score_norm"] = 0.5
        
        # Weighted fusion
        weights = {
            "vector": 0.5,  # Semantic similarity
            "bm25": 0.3,     # Keyword matching
            "graph": 0.2     # Entity relationships
        }
        
        for hit in all_hits:
            w = weights.get(hit["retriever"], 0.3)
            hit["fusion_score"] = round(hit["score_norm"] * w, 4)
        
        # Sort by fusion score and return top-k
        all_hits.sort(key=lambda x: x["fusion_score"], reverse=True)
        return all_hits[:k]


"""
BM25 lexical retriever for keyword-based search.
"""
import os
import json
from pathlib import Path
from typing import List, Dict
try:
    from rank_bm25 import BM25Okapi
except ImportError:
    BM25Okapi = None

class BM25Retriever:
    """
    Simple lexical retriever using BM25Okapi.
    Reads ingested text chunks from storage and performs keyword scoring.
    """
    def __init__(self, corpus_path: str = "./storage/text_chunks.json"):
        self.corpus_path = Path(corpus_path)
        self.texts = []
        self.metas = []
        self.model = None
        
        if BM25Okapi is None:
            print("⚠️  rank_bm25 not installed - BM25 retrieval disabled")
            return
        
        # Load corpus
        if self.corpus_path.exists():
            with open(self.corpus_path, 'r', encoding='utf-8') as f:
                try:
                    docs = json.load(f)
                    for d in docs:
                        if d.get("text"):
                            self.texts.append(d["text"])
                            self.metas.append(d)
                except json.JSONDecodeError:
                    print(f"⚠️  Could not parse {self.corpus_path}")
        
        # Build BM25 model
        if self.texts:
            self.tokens = [t.lower().split() for t in self.texts]
            self.model = BM25Okapi(self.tokens)
            print(f"✅ BM25 model built with {len(self.texts)} chunks")
        else:
            print("⚠️  No text corpus available for BM25")
    
    def retrieve(self, query: str, k: int = 5) -> List[Dict]:
        """Retrieve top-k chunks using BM25 scoring."""
        if not self.model or not self.texts:
            return []
        
        q_tokens = query.lower().split()
        scores = self.model.get_scores(q_tokens)
        
        # Rank by score
        ranked = sorted(
            zip(scores, self.metas),
            key=lambda x: x[0],
            reverse=True
        )[:k]
        
        results = []
        for i, (score, meta) in enumerate(ranked):
            results.append({
                "retriever": "bm25",
                "text": meta.get("text", ""),
                "doc_id": meta.get("doc_id", "unknown"),
                "page": meta.get("page", 0),
                "chunk_id": meta.get("id", meta.get("chunk_id", f"bm25_{i}")),
                "score": float(score),
                "metadata": meta
            })
        
        return results


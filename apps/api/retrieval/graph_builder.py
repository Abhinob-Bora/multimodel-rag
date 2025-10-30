"""
GraphRAG builder for entity-based reasoning and retrieval.
"""
import os
import json
import re
from pathlib import Path
from typing import List, Dict
try:
    import networkx as nx
except ImportError:
    nx = None

class GraphRAG:
    """
    Lightweight entity graph builder for reasoning-based retrieval.
    Builds graph of entities ↔ text chunks.
    """
    def __init__(self, corpus_path: str = "./storage/text_chunks.json"):
        self.graph = nx.Graph() if nx else None
        self.corpus_path = Path(corpus_path)
        self.entity_pattern = re.compile(r'\b[A-Z][a-zA-Z]{2,}\b')
        
        if nx is None:
            print("⚠️  networkx not installed - GraphRAG disabled")
            return
        
        # Load corpus and build graph
        if self.corpus_path.exists():
            with open(self.corpus_path, 'r', encoding='utf-8') as f:
                try:
                    docs = json.load(f)
                    self.build_graph(docs)
                    print(f"✅ Graph built with {len(self.graph.nodes)} nodes, {len(self.graph.edges)} edges")
                except json.JSONDecodeError:
                    print(f"⚠️  Could not parse {self.corpus_path}")
    
    def build_graph(self, docs: List[Dict]):
        """Build entity graph from documents."""
        if not self.graph:
            return
        
        for d in docs:
            text = d.get("text", "")
            # Extract capitalized entities (simple heuristic)
            entities = list(set(self.entity_pattern.findall(text)))
            
            chunk_id = d.get("id", d.get("chunk_id", f"chunk_{len(self.graph.nodes)}"))
            doc_id = d.get("doc_id", "unknown")
            page = d.get("page", 0)
            
            # Add chunk node
            self.graph.add_node(
                chunk_id,
                type="chunk",
                text=text,
                doc_id=doc_id,
                page=page
            )
            
            # Add entity nodes and edges
            for ent in entities:
                if ent not in self.graph:
                    self.graph.add_node(ent, type="entity")
                self.graph.add_edge(ent, chunk_id, weight=1.0)
    
    def query(self, query: str, k: int = 5) -> List[Dict]:
        """Find chunks connected to query entities."""
        if not self.graph:
            return []
        
        entities = list(set(self.entity_pattern.findall(query)))
        if not entities:
            return []
        
        scores = {}
        for entity in entities:
            if entity in self.graph:
                for neighbor in self.graph.neighbors(entity):
                    scores[neighbor] = scores.get(neighbor, 0) + 1
        
        # Rank by score
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:k]
        
        results = []
        for chunk_id, score in ranked:
            if chunk_id in self.graph:
                node = self.graph.nodes[chunk_id]
                results.append({
                    "retriever": "graph",
                    "chunk_id": chunk_id,
                    "text": node.get("text", ""),
                    "doc_id": node.get("doc_id", "unknown"),
                    "page": node.get("page", 0),
                    "score": float(score),
                    "metadata": node
                })
        
        return results
    
    def export_graph(self, path: str = "./storage/graph/graph.json"):
        """Export graph to JSON for visualization."""
        if not self.graph:
            return
        
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        data = nx.node_link_data(self.graph)
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        print(f"✅ Graph exported to {path}")


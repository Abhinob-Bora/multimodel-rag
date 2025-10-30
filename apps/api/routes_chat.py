import os
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from config import settings
from apps.api.ingest_utils import EmbeddingsAdapter, PineconeAdapter
from apps.api.clients_llm import GroqClient, SerperClient
from apps.api.retrieval.hybrid_retriever import HybridRetriever
from apps.api.obs.tracing import Trace

router = APIRouter()

# ---------------- Request/Response Models ----------------
class ChatRequest(BaseModel):
    query: str
    include_web: bool = False
    doc_id: Optional[str] = None
    top_k: int = 5

class Citation(BaseModel):
    kind: str  # "pdf", "pdf-image", or "web"
    doc_id: Optional[str] = None
    page: Optional[int] = None
    chunk_id: Optional[str] = None
    caption: Optional[str] = None
    title: Optional[str] = None
    url: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    citations: List[Citation]
    reasoning_path: Optional[List[str]] = None  # Explainability trace

# ---------------- Chat Logic ----------------
def retrieve_local_chunks(query: str, embedder: EmbeddingsAdapter, pinecone: PineconeAdapter, 
                         top_k: int = 5, doc_id: Optional[str] = None, namespace: str = "text") -> List[Dict[str, Any]]:
    """Retrieve top-K chunks from Pinecone."""
    query_vec = embedder.embed_texts([query])[0].tolist()
    
    if pinecone.disabled:
        # Mock retrieval: read from mock files
        from pathlib import Path
        from config import settings
        import json
        
        storage = Path(settings.STORAGE_PATH)
        mock_dir = storage / "mock_pinecone"
        chunks = []
        
        for mock_file in mock_dir.glob("*.json"):
            data = json.loads(mock_file.read_text(encoding="utf-8"))
            for item in data[:top_k]:
                meta = item.get("metadata", {})
                item_ns = item.get("namespace", "text")
                # Filter by namespace
                if item_ns != namespace:
                    continue
                if doc_id is None or meta.get("doc_id") == doc_id:
                    if namespace == "image":
                        chunks.append({
                            "text": meta.get("caption", "Image caption"),
                            "metadata": meta,
                            "score": 0.85
                        })
                    else:
                        chunks.append({
                            "text": f"Mock chunk text from {meta.get('doc_id', 'unknown')} page {meta.get('page', 0)}",
                            "metadata": meta,
                            "score": 0.85  # Mock similarity score
                        })
        return chunks[:top_k]
    else:
        # Real Pinecone query
            try:
                filter_dict = {"doc_id": {"$eq": doc_id}} if doc_id else None
                query_result = pinecone._index.query(
                    vector=query_vec,
                    top_k=top_k,
                    namespace=namespace,
                    include_metadata=True,
                    filter=filter_dict
                )
                chunks = []
                for match in query_result.get("matches", []):
                    meta = match.get("metadata", {})
                    if namespace == "image":
                        text = meta.get("caption", "")
                    else:
                        text = meta.get("text", "")
                    # Warn if text is missing (likely old ingestion before text was stored)
                    if not text:
                        import logging
                        logging.warning(f"Chunk {match.get('id')} has no text in metadata - may need re-ingestion")
                    chunks.append({
                        "text": text,
                        "metadata": meta,
                        "score": match.get("score", 0.0)
                    })
                return chunks
            except Exception as e:
                # Log error for debugging
                import logging
                logging.error(f"Pinecone query error: {e}")
                # Fallback to empty if query fails
                return []

def build_prompt(query: str, local_chunks: List[Dict], image_chunks: List[Dict], web_results: List[Dict]) -> List[Dict[str, str]]:
    """Build LLM prompt with context chunks."""
    context_parts = []
    idx = 1
    
    # Add text chunks
    for chunk in local_chunks:
        meta = chunk.get("metadata", {})
        text = chunk.get("text", "")
        context_parts.append(f"[#{idx}] {text}")
        idx += 1
    
    # Add image chunks with captions
    for chunk in image_chunks:
        meta = chunk.get("metadata", {})
        caption = meta.get("caption", chunk.get("text", ""))
        context_parts.append(f"[#{idx}] [Image on page {meta.get('page', 0)}]: {caption}")
        idx += 1
    
    # Add web results
    for web in web_results:
        snippet = web.get("snippet", "")
        context_parts.append(f"[#{idx}] {snippet}")
        idx += 1
    
    context = "\n".join(context_parts)
    
    system_msg = "You are a retrieval-augmented assistant. Answer the question using only the provided context. Cite each source using [Citation #N] format where N matches the context index."
    user_msg = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer:"
    
    return [
        {"role": "system", "content": system_msg},
        {"role": "user", "content": user_msg}
    ]

def parse_citations(answer: str, local_chunks: List[Dict], image_chunks: List[Dict], web_results: List[Dict]) -> List[Citation]:
    """Extract citations from answer text."""
    import re
    citations = []
    
    # Find all citation patterns like [Citation #1], [#2], etc.
    pattern = r'\[Citation\s+#(\d+)\]|\[#(\d+)\]'
    matches = re.findall(pattern, answer)
    
    text_count = len(local_chunks)
    image_count = len(image_chunks)
    
    for match in matches:
        idx = int(match[0] or match[1]) - 1  # Convert to 0-indexed
        
        if idx < text_count:
            # PDF text citation
            meta = local_chunks[idx].get("metadata", {})
            citations.append(Citation(
                kind="pdf",
                doc_id=meta.get("doc_id"),
                page=meta.get("page"),
                chunk_id=meta.get("chunk_id") or f"{meta.get('doc_id')}_p{meta.get('page', 0)}"
            ))
        elif idx < text_count + image_count:
            # PDF image citation
            img_idx = idx - text_count
            if img_idx < len(image_chunks):
                meta = image_chunks[img_idx].get("metadata", {})
                citations.append(Citation(
                    kind="pdf-image",
                    doc_id=meta.get("doc_id"),
                    page=meta.get("page"),
                    caption=meta.get("caption")
                ))
        elif idx < text_count + image_count + len(web_results):
            # Web citation
            web_idx = idx - text_count - image_count
            if web_idx < len(web_results):
                web = web_results[web_idx]
                citations.append(Citation(
                    kind="web",
                    title=web.get("title"),
                    url=web.get("link")
                ))
    
    # If no explicit citations, add first chunk/image/web as default
    if not citations:
        if local_chunks:
            meta = local_chunks[0].get("metadata", {})
            citations.append(Citation(
                kind="pdf",
                doc_id=meta.get("doc_id"),
                page=meta.get("page"),
                chunk_id=meta.get("chunk_id")
            ))
        elif image_chunks:
            meta = image_chunks[0].get("metadata", {})
            citations.append(Citation(
                kind="pdf-image",
                doc_id=meta.get("doc_id"),
                page=meta.get("page"),
                caption=meta.get("caption")
            ))
        elif web_results:
            citations.append(Citation(
                kind="web",
                title=web_results[0].get("title"),
                url=web_results[0].get("link")
            ))
    
    return citations

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint with hybrid RAG retrieval (BM25 + Graph + Vector)."""
    trace = Trace("/chat")
    trace.start("total")
    
    try:
        # Initialize adapters
        groq = GroqClient()
        serper = SerperClient()
        
        # Record metadata
        trace.record(
            include_web=request.include_web,
            doc_id=request.doc_id or "auto"
        )
        
        # Use hybrid retriever for text chunks
        trace.start("retrieve")
        hybrid_retriever = HybridRetriever()
        local_chunks = hybrid_retriever.retrieve(
            request.query,
            k=request.top_k,
            doc_id=request.doc_id
        )
        retrieve_ms = trace.stop("retrieve")
        
        # Extract reasoning path from hybrid results
        reasoning_path = [
            f"{hit['retriever']}:{hit.get('chunk_id', 'unknown')}:{hit.get('fusion_score', 0):.2f}"
            for hit in local_chunks
        ]
        
        # Legacy retrieval for image chunks (vector only)
        embedder = EmbeddingsAdapter()
        pinecone = PineconeAdapter(dim=384)
        image_chunks = []
        query_lower = request.query.lower()
        if any(word in query_lower for word in ["figure", "image", "chart", "graph", "diagram", "table", "picture", "visual"]):
            image_chunks = retrieve_local_chunks(
                request.query,
                embedder,
                pinecone,
                top_k=3,
                doc_id=request.doc_id,
                namespace="image"
            )
        
        # Retrieve web results if enabled
        web_results = []
        if request.include_web:
            trace.start("web_search")
            web_results = serper.search(request.query, top_k=3)
            trace.stop("web_search")
        
        if not local_chunks and not image_chunks and not web_results:
            raise HTTPException(
                status_code=404,
                detail="No relevant context found. Try uploading a PDF first or enabling web search."
            )
        
        # Build prompt
        trace.start("llm")
        messages = build_prompt(request.query, local_chunks, image_chunks, web_results)
        
        # Generate answer
        answer = groq.generate(messages, max_tokens=512)
        llm_ms = trace.stop("llm")
        
        # Parse citations
        citations = parse_citations(answer, local_chunks, image_chunks, web_results)
        
        # Complete trace
        trace.stop("total")
        trace.record(
            answer_tokens=len(answer.split()),
            citations_count=len(citations)
        )
        trace.write()
        
        return ChatResponse(
            answer=answer,
            citations=citations,
            reasoning_path=reasoning_path
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


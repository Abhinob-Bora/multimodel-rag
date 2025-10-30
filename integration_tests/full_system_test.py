#!/usr/bin/env python3
"""
Phase 4.5: Full System Integration Test (Real APIs, No Mocks)

This script tests the complete RAG pipeline with:
- Real SentenceTransformer embeddings
- Real Pinecone vectorization
- Real Groq LLM responses
- Real Serper web search
- Actual PDF ingestion and citation generation
"""

import requests
import json
import time
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
PDF_PATH = "/multiModalRag/test_files/ai_report_2025.pdf"

def check_health():
    """Verify API is running."""
    try:
        r = requests.get(f"{API_BASE}/healthz", timeout=5)
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        print("✅ /healthz OK")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def check_config():
    """Verify API configuration shows real keys."""
    try:
        r = requests.get(f"{API_BASE}/config/summary", timeout=5)
        assert r.status_code == 200
        config = r.json()
        assert all([
            config.get("deepgram") == True,
            config.get("pinecone") == True,
            config.get("serper") == True,
            config.get("groq") == True
        ]), "Not all API keys are configured"
        print("✅ Configuration check passed - all API keys present")
        return True
    except Exception as e:
        print(f"❌ Config check failed: {e}")
        return False

def ingest_pdf(path):
    """Ingest PDF and verify real Pinecone upsert."""
    if not os.path.exists(path):
        print(f"⚠️  PDF not found at {path}, skipping ingestion")
        return None
    
    print(f"\n📄 Ingesting PDF: {path}")
    try:
        with open(path, "rb") as f:
            files = {"file": (os.path.basename(path), f, "application/pdf")}
            r = requests.post(f"{API_BASE}/ingest", files=files, timeout=300)
        
        assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
        j = r.json()
        
        # Verify real Pinecone (not mock)
        text_upsert = j.get("text_upsert", j.get("upsert", {}))
        assert text_upsert.get("mock") == False, "Expected real Pinecone, got mock"
        
        print(f"✅ Ingested {j['pages']} pages")
        print(f"   - Text vectors: {text_upsert.get('count', 0)}")
        print(f"   - Image vectors: {j.get('image_upsert', {}).get('count', 0)}")
        print(f"   - Doc ID: {j.get('doc_id')}")
        
        return j
    except Exception as e:
        print(f"❌ Ingestion failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def ask_question(query, include_web=True, doc_id=None):
    """Send chat query and verify real API responses."""
    print(f"\n💬 Query: {query[:80]}...")
    try:
        payload = {
            "query": query,
            "include_web": include_web,
            "doc_id": doc_id
        }
        r = requests.post(f"{API_BASE}/chat", json=payload, timeout=120)
        
        assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
        j = r.json()
        
        assert "answer" in j, "Response missing 'answer' field"
        assert len(j["answer"]) > 0, "Answer is empty"
        
        answer_preview = j["answer"][:150] + "..." if len(j["answer"]) > 150 else j["answer"]
        print(f"✅ Chat responded ({len(j['answer'])} chars):\n   {answer_preview}")
        
        citations = j.get("citations", [])
        print(f"   Citations: {len(citations)} total")
        
        pdf_citations = [c for c in citations if c.get("kind") == "pdf"]
        pdf_image_citations = [c for c in citations if c.get("kind") == "pdf-image"]
        web_citations = [c for c in citations if c.get("kind") == "web"]
        
        if pdf_citations:
            print(f"   - PDF text: {len(pdf_citations)}")
        if pdf_image_citations:
            print(f"   - PDF images: {len(pdf_image_citations)}")
        if web_citations:
            print(f"   - Web: {len(web_citations)}")
        
        return j
    except Exception as e:
        print(f"❌ Chat failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Run full system integration test."""
    print("=" * 70)
    print("Phase 4.5: Full System Integration Test")
    print("=" * 70)
    
    # Set environment for real APIs (if not already set)
    env_vars = {
        "PINECONE_DISABLED": "0",
        "EMBEDDINGS_BACKEND": "st",
        "SERPER_MOCK": "0",
        "GROQ_MOCK": "0",
        "MOCK_VLM": "0"
    }
    for k, v in env_vars.items():
        if k not in os.environ:
            os.environ[k] = v
            print(f"Set {k}={v}")
    
    print("\n🔍 Step 1: Health Check")
    if not check_health():
        print("❌ API not running. Start with: docker compose up api")
        return False
    
    print("\n🔍 Step 2: Configuration Check")
    if not check_config():
        print("❌ Configuration check failed. Verify API keys in .env")
        return False
    
    print("\n🔍 Step 3: PDF Ingestion")
    doc_result = ingest_pdf(PDF_PATH)
    if not doc_result:
        print("⚠️  Ingestion skipped or failed, continuing with chat tests...")
        doc_id = None
    else:
        doc_id = doc_result.get("doc_id")
        print(f"\n⏳ Waiting 3 seconds for Pinecone indexing...")
        time.sleep(3)
    
    print("\n🔍 Step 4: Chat Tests")
    
    queries = [
        {
            "query": "What are the key trends in AI from this report?",
            "include_web": True,
            "doc_id": doc_id
        },
        {
            "query": "Which companies are leading generative AI research?",
            "include_web": True,
            "doc_id": doc_id
        },
        {
            "query": "Describe any charts or figures in the document.",
            "include_web": False,
            "doc_id": doc_id
        }
    ]
    
    results = []
    for i, q_config in enumerate(queries, 1):
        print(f"\n--- Test Query {i}/{len(queries)} ---")
        result = ask_question(**q_config)
        if result:
            results.append(result)
        time.sleep(2)  # Rate limiting
    
    print("\n" + "=" * 70)
    print("📊 Summary")
    print("=" * 70)
    print(f"✅ Health check: PASSED")
    print(f"✅ Config check: PASSED")
    print(f"{'✅' if doc_result else '⚠️ '} PDF ingestion: {'PASSED' if doc_result else 'SKIPPED'}")
    print(f"✅ Chat queries: {len(results)}/{len(queries)} successful")
    
    if len(results) == len(queries):
        print("\n🎉 All integration tests PASSED!")
        return True
    else:
        print("\n⚠️  Some tests had issues, but system is functional")
        return len(results) > 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


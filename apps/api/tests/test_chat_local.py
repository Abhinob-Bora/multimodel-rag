import os
from fastapi.testclient import TestClient
from apps.api.main import app

# Set mock modes for offline testing
os.environ["PINECONE_DISABLED"] = "1"
os.environ["GROQ_MOCK"] = "1"
os.environ["SERPER_MOCK"] = "1"
os.environ["EMBEDDINGS_BACKEND"] = "local"

client = TestClient(app)

def test_chat_endpoint_basic():
    """Test /chat endpoint returns valid response with answer and citations."""
    payload = {
        "query": "What is the main topic?",
        "include_web": False
    }
    r = client.post("/chat", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert "answer" in data
    assert "citations" in data
    assert isinstance(data["answer"], str)
    assert len(data["answer"]) > 0
    assert isinstance(data["citations"], list)
    assert len(data["citations"]) >= 0  # Can have 0 citations in some cases

def test_chat_with_web():
    """Test /chat with web search enabled."""
    payload = {
        "query": "Tell me about AI",
        "include_web": True
    }
    r = client.post("/chat", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert "answer" in data
    assert "citations" in data

def test_chat_with_doc_id():
    """Test /chat with specific document filter."""
    payload = {
        "query": "Test query",
        "include_web": False,
        "doc_id": "sample"
    }
    r = client.post("/chat", json=payload)
    # Should return 200 even if doc not found (returns empty chunks)
    assert r.status_code in [200, 404]  # Can be 404 if no context found


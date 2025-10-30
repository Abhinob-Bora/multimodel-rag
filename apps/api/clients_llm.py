import os
import json
import requests
from pathlib import Path
from typing import List, Dict, Any, Optional
from config import settings

STORAGE = Path(settings.STORAGE_PATH)
(STORAGE / "web_cache").mkdir(parents=True, exist_ok=True)

# ---------------- Groq Client ----------------
class GroqClient:
    def __init__(self):
        self.mock = os.getenv("GROQ_MOCK", "0") == "1"
        self.api_key = settings.GROQ_API_KEY
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.3-70b-versatile"  # Updated to current model

    def generate(self, messages: List[Dict[str, str]], max_tokens: int = 512) -> str:
        if self.mock:
            # Return deterministic mock response for tests
            return "This is a mock response based on the provided context. The answer addresses the query using the retrieved information. [Citation #1]"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "messages": messages,
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": 0.7
        }
        try:
            r = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            raise Exception(f"Groq API error: {e}")

# ---------------- Serper Client ----------------
class SerperClient:
    def __init__(self):
        self.mock = os.getenv("SERPER_MOCK", "0") == "1"
        self.api_key = "SERPER_API_KEY"
        self.base_url = "https://google.serper.dev/search"

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        if self.mock:
            # Return mock web results for tests
            return [
                {
                    "title": "Mock Web Result 1",
                    "link": "https://example.com/result1",
                    "snippet": "This is a mock web search result for the query."
                },
                {
                    "title": "Mock Web Result 2",
                    "link": "https://example.com/result2",
                    "snippet": "Another mock result providing relevant information."
                }
            ]

        # Check cache first
        cache_file = STORAGE / "web_cache" / f"{hash(query) % 10000}.json"
        if cache_file.exists():
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if cached.get("query") == query:
                return cached.get("results", [])[:top_k]

        headers = {
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json"
        }
        payload = {"q": query}

        try:
            r = requests.post(self.base_url, headers=headers, json=payload, timeout=10)
            r.raise_for_status()
            data = r.json()
            
            results = []
            for item in data.get("organic", [])[:top_k]:
                results.append({
                    "title": item.get("title", ""),
                    "link": item.get("link", ""),
                    "snippet": item.get("snippet", "")
                })

            # Cache results
            cache_file.write_text(
                json.dumps({"query": query, "results": results}, indent=2),
                encoding="utf-8"
            )

            return results
        except Exception as e:
            # Fallback to empty results if API fails
            return []


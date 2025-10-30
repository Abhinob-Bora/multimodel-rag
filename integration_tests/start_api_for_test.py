#!/usr/bin/env python3
"""Helper script to start FastAPI server for integration testing."""
import subprocess
import sys
import os
from pathlib import Path

# Set environment for real APIs
env = os.environ.copy()
env.update({
    "PINECONE_DISABLED": "0",
    "EMBEDDINGS_BACKEND": "st",
    "SERPER_MOCK": "0",
    "GROQ_MOCK": "0",
    "MOCK_VLM": "0"
})

# Set PYTHONPATH
root = Path(__file__).parent.parent
env["PYTHONPATH"] = str(root)

print("Starting FastAPI server with real API configuration...")
print("Environment: PINECONE_DISABLED=0, EMBEDDINGS_BACKEND=st, SERPER_MOCK=0, GROQ_MOCK=0")
print("Server will start at http://localhost:8000")
print("\nPress Ctrl+C to stop the server\n")

# Start uvicorn
cmd = [
    sys.executable, "-m", "uvicorn",
    "apps.api.main:app",
    "--host", "0.0.0.0",
    "--port", "8000"
]

subprocess.run(cmd, cwd=root, env=env)


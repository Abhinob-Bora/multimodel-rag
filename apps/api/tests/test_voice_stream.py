"""
Tests for voice streaming endpoints (WebSocket and REST).
"""
import os
import pytest
import asyncio
import json
from fastapi.testclient import TestClient

# Set mock mode for tests
os.environ["DEEPGRAM_MOCK"] = "1"
os.environ["PINECONE_DISABLED"] = "1"
os.environ["GROQ_MOCK"] = "1"
os.environ["SERPER_MOCK"] = "1"

from apps.api.main import app

client = TestClient(app)

def test_transcribe_rest_endpoint():
    """Test REST transcription endpoint with mock."""
    # Create a simple mock audio file (minimal WAV header)
    import io
    # Minimal WAV file header
    wav_header = b'RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88\x58\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00'
    audio_file = io.BytesIO(wav_header)
    
    response = client.post(
        "/transcribe",
        files={"audio": ("test.wav", audio_file, "audio/wav")}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "transcript" in data
    assert data.get("mock") == True
    assert len(data["transcript"]) > 0

@pytest.mark.asyncio
async def test_websocket_mock_stream():
    """Test WebSocket streaming with mock mode."""
    from fastapi import WebSocket
    from apps.api.routes_voice_stream import transcribe_stream
    
    # Create a mock WebSocket connection
    class MockWebSocket:
        def __init__(self):
            self.received = []
            self.accepted = False
        
        async def accept(self):
            self.accepted = True
        
        async def send_json(self, data):
            self.received.append(data)
        
        async def close(self):
            pass
        
        async def receive_bytes(self):
            await asyncio.sleep(0.1)
            return b'\x00' * 1600  # Mock audio chunk
        
        async def iter_bytes(self):
            for _ in range(3):
                await asyncio.sleep(0.1)
                yield b'\x00' * 1600
    
    ws = MockWebSocket()
    
    # Run the endpoint
    await transcribe_stream(ws)
    
    # Check that we received transcript messages
    assert ws.accepted
    assert len(ws.received) > 0
    
    # Check that we got transcript messages
    transcript_msgs = [m for m in ws.received if m.get("type") == "transcript"]
    assert len(transcript_msgs) > 0
    
    # Check that we got a done message
    done_msgs = [m for m in ws.received if m.get("type") == "done"]
    assert len(done_msgs) > 0


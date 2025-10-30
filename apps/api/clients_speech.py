"""
Deepgram client for speech-to-text transcription.
Supports both REST API (simple) and WebSocket streaming (real-time).
"""
import os
from config import settings

class DeepgramClient:
    """Client for Deepgram speech-to-text API."""
    
    def __init__(self):
        self.mock = os.getenv("DEEPGRAM_MOCK", "0") == "1"  # Default to real API
        self.api_key = settings.DEEPGRAM_API_KEY
        self.rest_url = "https://api.deepgram.com/v1/listen"
    
    def get_headers(self):
        """Get headers for Deepgram API requests.
        Note: Do not set Content-Type for raw audio - Deepgram auto-detects format."""
        return {
            "Authorization": f"Token {self.api_key}"
        }


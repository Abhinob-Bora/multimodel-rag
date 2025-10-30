"""
REST endpoint for audio transcription (fallback for browsers without WebSocket support).
"""
import os
import requests
from fastapi import APIRouter, UploadFile, File, HTTPException
from apps.api.clients_speech import DeepgramClient

router = APIRouter()

@router.post("/transcribe")
async def transcribe_audio(audio: UploadFile = File(...)):
    """REST endpoint to transcribe uploaded audio file."""
    client = DeepgramClient()
    
    if client.mock:
        # Return mock transcription
        return {"transcript": "This is a mock transcription of the audio input. Testing one two three.", "mock": True}
    
    if not client.api_key:
        raise HTTPException(status_code=500, detail="Deepgram API key not configured")
    
    # Read audio data
    audio_data = await audio.read()
    
    try:
        # Determine content type from file extension
        content_type = audio.content_type or "audio/wav"
        
        # Send to Deepgram REST API with proper format
        # Deepgram accepts raw audio bytes and auto-detects format (no Content-Type header)
        headers = client.get_headers()
        
        params = {
            "model": "nova-2",
            "punctuate": "true",
            "diarize": "false",
            "language": "en"
        }
        
        response = requests.post(
            client.rest_url,
            headers=headers,
            data=audio_data,
            params=params,
            timeout=30
        )
        
        response.raise_for_status()
        
        result = response.json()
        # Extract transcript from Deepgram response
        transcript = ""
        if "results" in result:
            channels = result.get("results", {}).get("channels", [])
            if channels:
                alternatives = channels[0].get("alternatives", [])
                if alternatives:
                    transcript = alternatives[0].get("transcript", "")
        
        if not transcript:
            # Fallback: try alternative response format
            transcript = result.get("transcript", "") or result.get("text", "")
        
        return {
            "transcript": transcript,
            "mock": False
        }
    except requests.exceptions.HTTPError as e:
        error_msg = f"Deepgram API error: {e.response.status_code}"
        if e.response.text:
            try:
                error_data = e.response.json()
                error_msg += f" - {error_data.get('err_msg', e.response.text)}"
            except:
                error_msg += f" - {e.response.text}"
        raise HTTPException(status_code=500, detail=error_msg)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Deepgram transcription error: {str(e)}")


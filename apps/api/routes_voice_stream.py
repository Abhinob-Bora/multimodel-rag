"""
WebSocket endpoint for real-time Deepgram streaming transcription.
Proxies audio between browser and Deepgram WebSocket API.
"""
import os
import asyncio
import json
import websockets
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from apps.api.clients_speech import DeepgramClient

router = APIRouter()

@router.websocket("/transcribe-stream")
async def transcribe_stream(ws: WebSocket):
    """WebSocket endpoint that streams audio to Deepgram and returns transcripts."""
    await ws.accept()
    
    client = DeepgramClient()
    
    if client.mock:
        # Mock stream output for offline testing
        mock_words = ["testing", "one", "two", "three"]
        for word in mock_words:
            await ws.send_json({"type": "transcript", "text": word})
            await asyncio.sleep(0.5)
        await ws.send_json({"type": "done"})
        await ws.close()
        return
    
    # Real Deepgram WebSocket connection
    if not client.api_key:
        await ws.send_json({"type": "error", "message": "Deepgram API key not configured"})
        await ws.close()
        return
    
    uri = "wss://api.deepgram.com/v1/listen?encoding=linear16&sample_rate=16000&channels=1&model=nova-2&punctuate=true&interim_results=true"
    headers = [("Authorization", f"Token {client.api_key}")]
    
    try:
        async with websockets.connect(uri, extra_headers=headers) as dg_ws:
            
            async def from_client():
                """Forward audio from client to Deepgram."""
                try:
                    while True:
                        message = await ws.receive_bytes()
                        await dg_ws.send(message)
                except WebSocketDisconnect:
                    await dg_ws.close()
                except Exception as e:
                    print(f"Error forwarding to Deepgram: {e}")
                    await dg_ws.close()
            
            async def from_deepgram():
                """Forward transcripts from Deepgram to client."""
                try:
                    async for msg in dg_ws:
                        data = json.loads(msg)
                        # Extract transcript from Deepgram response
                        transcript = ""
                        if "channel" in data:
                            alternatives = data["channel"].get("alternatives", [])
                            if alternatives:
                                transcript = alternatives[0].get("transcript", "")
                        elif "transcript" in data:
                            transcript = data["transcript"]
                        
                        if transcript:
                            await ws.send_json({
                                "type": "transcript",
                                "text": transcript,
                                "is_final": data.get("is_final", False)
                            })
                except Exception as e:
                    print(f"Error receiving from Deepgram: {e}")
            
            # Run both coroutines concurrently
            await asyncio.gather(from_client(), from_deepgram(), return_exceptions=True)
    
    except Exception as e:
        await ws.send_json({"type": "error", "message": str(e)})
    finally:
        try:
            await ws.close()
        except:
            pass


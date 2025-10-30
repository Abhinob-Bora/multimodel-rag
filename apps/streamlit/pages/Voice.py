"""
Streamlit page for real-time voice input with Deepgram streaming.
Provides live transcription and sends to chat.
"""
import os
import json
import streamlit as st
import requests
from dotenv import load_dotenv
load_dotenv()

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
WS_BASE = API_BASE.replace("http://", "ws://").replace("https://", "wss://")

st.set_page_config(page_title="🎙️ Live Voice", layout="wide")
st.title("🎧 Real-Time Voice Chat")

# Session state
if "recording" not in st.session_state:
    st.session_state.recording = False
if "transcript_parts" not in st.session_state:
    st.session_state.transcript_parts = []
if "final_text" not in st.session_state:
    st.session_state.final_text = ""

st.info("💡 Click 'Start Recording' to begin. Speak clearly into your microphone. The transcript will update in real-time.")

col1, col2, col3 = st.columns([2, 1, 1])

transcript_display = st.empty()
status_display = st.empty()

# Check if WebSocket is supported
st.markdown("---")
st.subheader("🎤 Voice Recording")

# For now, we'll use a simpler approach: record audio chunks and send to a REST endpoint
# WebSocket in Streamlit requires JavaScript integration which is more complex

# Alternative: Use Streamlit's audio_input and send to REST endpoint
audio_data = st.audio_input("Record audio (max 30 seconds)")

if audio_data:
    st.session_state.final_text = "Processing audio..."
    
    with st.spinner("Transcribing audio..."):
        # Save audio temporarily
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
            tmp_file.write(audio_data.read())
            tmp_path = tmp_file.name
        
        try:
            # Send to backend for transcription (REST endpoint - we'll create this)
            files = {"audio": ("recording.wav", open(tmp_path, "rb"), "audio/wav")}
            r = requests.post(
                f"{API_BASE}/transcribe",
                files=files,
                timeout=30
            )
            
            if r.status_code == 200:
                data = r.json()
                st.session_state.final_text = data.get("transcript", "")
                st.success("✅ Transcription complete!")
            else:
                st.error(f"Transcription failed: {r.status_code} - {r.text}")
                st.session_state.final_text = ""
        except Exception as e:
            st.error(f"Error: {str(e)}")
        finally:
            import os as os_module
            import time
            if os_module.path.exists(tmp_path):
                try:
                    time.sleep(1)  # allow streamlit/audio player to close file
                    os_module.remove(tmp_path)
                except PermissionError:
                    time.sleep(2)
                    try:
                        os_module.remove(tmp_path)
                    except Exception as e:
                        st.warning(f"Could not delete temp file: {tmp_path} ({e})")

# Display transcript
if st.session_state.final_text:
    final_transcript = st.text_area(
        "📝 Transcript",
        value=st.session_state.final_text,
        height=100
    )
    st.session_state.final_text = final_transcript
    
    if st.button("💬 Send to Chat", type="primary"):
        if st.session_state.final_text:
            payload = {
                "query": st.session_state.final_text,
                "include_web": True
            }
            with st.spinner("Asking chat..."):
                try:
                    r = requests.post(
                        f"{API_BASE}/chat",
                        json=payload,
                        timeout=90
                    )
                    
                    if r.status_code == 200:
                        data = r.json()
                        
                        st.markdown("---")
                        st.subheader("💬 Chat Response")
                        st.write(data.get("answer", ""))
                        
                        # Display citations
                        citations = data.get("citations", [])
                        if citations:
                            st.subheader("📚 Citations")
                            for i, c in enumerate(citations):
                                if c.get("kind") == "pdf" or c.get("kind") == "pdf-image":
                                    doc_id = c.get("doc_id")
                                    page = c.get("page")
                                    if doc_id and page:
                                        img_url = f"{API_BASE}/page-image?doc_id={doc_id}&page={page}"
                                        st.image(img_url, caption=f"📄 {doc_id} p.{page}", width=300)
                                elif c.get("kind") == "web":
                                    title = c.get("title", "Web source")
                                    url = c.get("url", "#")
                                    st.markdown(f"🌐 [{title}]({url})")
                    else:
                        st.error(f"Chat error: {r.status_code} - {r.text}")
                except Exception as e:
                    st.error(f"Error sending to chat: {str(e)}")

st.markdown("---")
st.markdown("""
**Note:** This is a simplified version using REST API. 
For true real-time streaming WebSocket transcription, you would need to:
1. Use Streamlit's `st.components.v1.html()` to embed a custom WebSocket client
2. Handle audio recording in the browser via JavaScript
3. Connect directly to `/transcribe-stream` WebSocket endpoint

The WebSocket endpoint is available at: `ws://localhost:8001/transcribe-stream`
""")


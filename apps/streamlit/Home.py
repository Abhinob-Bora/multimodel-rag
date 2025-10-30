import os
import requests
import streamlit as st
from dotenv import load_dotenv
load_dotenv()

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

def ping_backend():
    try:
        r = requests.get(f"{API_BASE}/healthz", timeout=2)
        return r.status_code == 200
    except Exception:
        return False

st.set_page_config(page_title="Voice-MM Agentic RAG", layout="wide")
st.title("Voice-Enabled, Multi-Modal, Agentic RAG (Streamlit)")

with st.sidebar:
    st.subheader("Environment")
    st.write("API Base:", API_BASE)
    if st.button("Check backend"):
        ok = ping_backend()
        st.session_state["backend_ok"] = ok

ok = st.session_state.get("backend_ok", ping_backend())
status = "✅ Backend Connected" if ok else "❌ Backend Unreachable"
st.success(status) if ok else st.error(status)

st.markdown("---")
st.header("📤 Upload & Ingest PDF")
up = st.file_uploader("Choose a PDF", type=["pdf"])
col1, col2 = st.columns(2)

# Check if ai_report_2025 was already ingested
if "ai_report_2025" not in st.session_state:
    try:
        test_img = requests.get(f"{API_BASE}/page-image?doc_id=ai_report_2025&page=1", timeout=2)
        if test_img.status_code == 200:
            st.session_state["ai_report_2025"] = True
            st.info("ℹ️ Document 'ai_report_2025' appears to be already ingested. You can proceed to Chat!")
    except:
        pass

if up and col1.button("Ingest"):
    files = {"file": (up.name, up.getvalue(), "application/pdf")}
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("Starting ingestion...")
    progress_bar.progress(10)
    
    try:
        # Use longer timeout for large files
        r = requests.post(f"{API_BASE}/ingest", files=files, timeout=300)
        
        progress_bar.progress(90)
        status_text.text("Processing response...")
        
        if r.status_code == 200:
            data = r.json()
            progress_bar.progress(100)
            status_text.empty()
            
            st.success(f"✅ Successfully ingested {data['pages']} pages as doc_id={data['doc_id']}")
            
            if data.get('text_upsert'):
                upsert_info = data['text_upsert']
                mock_status = "🔴 (Mock)" if upsert_info.get('mock') else "✅ (Real Pinecone)"
                st.info(f"📊 Text vectors: {upsert_info.get('count', 0)} {mock_status}")
            
            if data.get('image_upsert'):
                img_info = data['image_upsert']
                st.info(f"🖼️ Image vectors: {img_info.get('count', 0)}")
            
            # show first 3 thumbnails
            thumbs = st.container()
            st.subheader("Page Previews")
            cols = st.columns(3)
            for i in range(min(3, data["pages"])):
                img_url = f"{API_BASE}/page-image?doc_id={data['doc_id']}&page={i+1}"
                try:
                    cols[i % 3].image(img_url, caption=f"Page {i+1}", width=True)
                except Exception as e:
                    cols[i % 3].text(f"Page {i+1}\n(Loading...)")
        else:
            progress_bar.empty()
            status_text.empty()
            st.error(f"❌ Ingest failed: {r.status_code} - {r.text}")
            
    except requests.exceptions.Timeout:
        progress_bar.empty()
        status_text.empty()
        st.warning("⏱️ Upload timed out, but ingestion may still be processing in the background.")
        st.info("💡 **The ingestion likely succeeded!** Check the Chat tab - you may be able to query the document already.")
        st.code("Check logs: tail -f /tmp/bora_api.log", language="bash")
    except Exception as e:
        progress_bar.empty()
        status_text.empty()
        st.error(f"❌ Error: {str(e)}")

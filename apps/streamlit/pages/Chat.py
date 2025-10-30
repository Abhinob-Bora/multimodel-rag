import os
import requests
import streamlit as st
from dotenv import load_dotenv
load_dotenv()

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="Chat - Voice-MM RAG", layout="wide")
st.title("💬 Chat with Your Documents")

# Sidebar controls
with st.sidebar:
    st.subheader("Settings")
    include_web = st.checkbox("Include Web Search", value=False)
    doc_id = st.text_input("Document ID (optional)", placeholder="ai_report_2025")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "citations" in msg and msg["citations"]:
            st.markdown("**Citations:**")
            cols = st.columns(min(len(msg["citations"]), 3))
            for i, cit in enumerate(msg["citations"]):
                with cols[i % len(cols)]:
                    if cit["kind"] == "pdf-image":
                        # Show PDF page thumbnail for image citation
                        img_url = f"{API_BASE}/page-image?doc_id={cit.get('doc_id')}&page={cit.get('page')}"
                        try:
                            st.image(img_url, caption=cit.get("caption", "Figure"), width=200)
                            st.caption(f"📊 {cit.get('doc_id')} p.{cit.get('page')}")
                        except:
                            st.caption(f"📊 [Figure p.{cit.get('page')}]: {cit.get('caption', 'Image')}")
                    elif cit["kind"] == "pdf":
                        if cit.get("page"):
                            # Show PDF page thumbnail
                            img_url = f"{API_BASE}/page-image?doc_id={cit.get('doc_id')}&page={cit.get('page')}"
                            try:
                                st.image(img_url, caption=f"Page {cit.get('page')}", width=150)
                            except:
                                st.caption(f"[PDF p.{cit.get('page')}]")
                    elif cit["kind"] == "web":
                        st.markdown(f"[🌐 {cit.get('title', 'Link')}]({cit.get('url')})")

# Chat input
if prompt := st.chat_input("Ask a question about your documents..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get assistant response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            payload = {
                "query": prompt,
                "include_web": include_web,
                "doc_id": doc_id if doc_id else None
            }
            
            try:
                r = requests.post(f"{API_BASE}/chat", json=payload, timeout=60)
                r.raise_for_status()
                data = r.json()
                
                answer = data.get("answer", "")
                citations = data.get("citations", [])
                
                # Display answer
                st.markdown(answer)
                
                # Display citations
                if citations:
                    st.markdown("**Citations:**")
                    cols = st.columns(min(len(citations), 3))
                    for i, cit in enumerate(citations):
                        with cols[i % len(cols)]:
                            if cit.get("kind") == "pdf-image":
                                # Show PDF page thumbnail for image citation
                                img_url = f"{API_BASE}/page-image?doc_id={cit.get('doc_id')}&page={cit.get('page')}"
                                try:
                                    st.image(img_url, caption=cit.get("caption", "Figure"), width=200)
                                    st.caption(f"📊 {cit.get('doc_id')} p.{cit.get('page')}")
                                except:
                                    st.caption(f"📊 [Figure p.{cit.get('page')}]: {cit.get('caption', 'Image')}")
                            elif cit.get("kind") == "pdf" and cit.get("page"):
                                # Show PDF page thumbnail
                                img_url = f"{API_BASE}/page-image?doc_id={cit.get('doc_id')}&page={cit.get('page')}"
                                try:
                                    st.image(img_url, caption=f"Page {cit.get('page')}", width=150)
                                    st.caption(f"📄 {cit.get('doc_id')} p.{cit.get('page')}")
                                except:
                                    st.caption(f"📄 [PDF p.{cit.get('page')}]")
                            elif cit.get("kind") == "web":
                                st.markdown(f"[🌐 {cit.get('title', 'Web Link')}]({cit.get('url')})")
                
                # Add to history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "citations": citations
                })
                
            except Exception as e:
                error_msg = f"Error: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg
                })


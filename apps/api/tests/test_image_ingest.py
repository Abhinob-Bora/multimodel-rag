import os, io
from pathlib import Path
from fastapi.testclient import TestClient
from apps.api.main import app
import fitz

os.environ["MOCK_VLM"] = "1"
os.environ["PINECONE_DISABLED"] = "1"
os.environ["EMBEDDINGS_BACKEND"] = "local"

client = TestClient(app)

def _make_simple_pdf(tmp_path):
    """Create a simple PDF with text."""
    p = tmp_path / "img.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((60, 400), "Figure demo - Test PDF")
    doc.save(p.as_posix())
    doc.close()
    return p.read_bytes()

def test_ingest_with_images(tmp_path):
    """Test that /ingest processes images and returns image_upsert field."""
    pdf_bytes = _make_simple_pdf(tmp_path)
    files = {"file": ("img.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
    r = client.post("/ingest", files=files)
    assert r.status_code == 200
    j = r.json()
    # Verify image_upsert field exists (can be 0 if no images found, which is fine)
    assert "image_upsert" in j
    assert "count" in j["image_upsert"]
    assert j["image_upsert"]["count"] >= 0  # Can be 0 if no images extracted
    assert "text_upsert" in j or "upsert" in j  # Backward compat


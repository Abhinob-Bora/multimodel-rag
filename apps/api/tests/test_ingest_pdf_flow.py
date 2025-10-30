import os, io
from pathlib import Path
from fastapi.testclient import TestClient
from apps.api.main import app
import fitz

os.environ["PINECONE_DISABLED"] = "1"  # avoid network in tests
os.environ["EMBEDDINGS_BACKEND"] = "local"

client = TestClient(app)

def _make_sample_pdf(tmp_path: Path) -> bytes:
    p = tmp_path / "sample.pdf"
    doc = fitz.open()
    for i in range(2):
        page = doc.new_page()
        page.insert_text((72, 72), f"Hello Page {i+1}. This is a test paragraph about AI and markets.")
    doc.save(p.as_posix())
    return p.read_bytes()

def test_ingest_and_page_image(tmp_path):
    pdf_bytes = _make_sample_pdf(tmp_path)
    files = {"file": ("sample.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
    r = client.post("/ingest", files=files)
    assert r.status_code == 200
    data = r.json()
    assert data["pages"] == 2
    doc_id = data["doc_id"]

    # ensure thumbnails exist via endpoint
    r2 = client.get(f"/page-image?doc_id={doc_id}&page=1")
    assert r2.status_code == 200
    assert r2.headers["content-type"].startswith("image/png")


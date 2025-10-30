import os
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from config import settings
from .main import app  # ensure router lives with the main app package structure
from . import main as _  # to ensure app is importable in tests

from apps.api.ingest_utils import (
    parse_pdf, render_page_png, EmbeddingsAdapter, PineconeAdapter, 
    upsert_text_chunks, upsert_image_chunks, VLMCaptioner
)
from apps.api.obs.tracing import Trace

router = APIRouter()

STORAGE = Path(settings.STORAGE_PATH)
PAGES_DIR = STORAGE / "pages"
UPLOADS_DIR = STORAGE / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

@router.post("/ingest")
async def ingest_pdf(file: UploadFile = File(None), file_path: str | None = None, doc_id: str | None = None):
    trace = Trace("/ingest")
    trace.start("total")
    
    if not file and not file_path:
        raise HTTPException(status_code=400, detail="Provide a PDF file or file_path")

    if file:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files supported")
        doc_id = (doc_id or Path(file.filename).stem).replace(" ", "_")
        dest = UPLOADS_DIR / f"{doc_id}.pdf"
        with open(dest, "wb") as f:
            f.write(await file.read())
        pdf_path = dest
    else:
        pdf_path = Path(file_path)
        if not pdf_path.exists():
            raise HTTPException(status_code=404, detail="file_path not found")
        doc_id = (doc_id or pdf_path.stem).replace(" ", "_")

    # Parse PDF
    trace.start("parse_pdf")
    parsed = parse_pdf(pdf_path)
    trace.stop("parse_pdf")
    
    # Render pages
    trace.start("render_pages")
    out_dir = PAGES_DIR / doc_id
    for p in range(parsed["page_count"]):
        render_page_png(pdf_path, p, out_dir)
    trace.stop("render_pages")

    # Embed text
    trace.start("embed_text")
    embedder = EmbeddingsAdapter()
    pine = PineconeAdapter(dim=384)
    upsert_summary = upsert_text_chunks(doc_id, parsed, embedder, pine)
    trace.stop("embed_text")
    
    # Process images
    trace.start("image_pass")
    captioner = VLMCaptioner()
    img_summary = upsert_image_chunks(doc_id, pdf_path, captioner, embedder, pine)
    trace.stop("image_pass")
    
    # Complete trace
    trace.stop("total")
    trace.record(
        doc_id=doc_id,
        pages=parsed["page_count"],
        text_vecs=upsert_summary.get("count", 0),
        img_vecs=img_summary.get("count", 0)
    )
    trace.write()

    return {
        "doc_id": doc_id,
        "pages": parsed["page_count"],
        "render_dir": str(out_dir),
        "text_upsert": upsert_summary,
        "image_upsert": img_summary
    }

@router.get("/page-image")
async def page_image(doc_id: str = Query(...), page: int = Query(..., ge=1)):
    img = PAGES_DIR / doc_id / f"p{page}.png"
    if not img.exists():
        raise HTTPException(status_code=404, detail="Page image not found")
    return FileResponse(img, media_type="image/png")


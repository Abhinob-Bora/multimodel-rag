import io, os, json, hashlib
from pathlib import Path
from typing import List, Dict, Any, Tuple
import fitz  # PyMuPDF
import numpy as np

from config import settings

STORAGE = Path(settings.STORAGE_PATH)
(STORAGE / "pages").mkdir(parents=True, exist_ok=True)
(STORAGE / "mock_pinecone").mkdir(parents=True, exist_ok=True)

# ---------------- Embeddings Adapter ----------------
class EmbeddingsAdapter:
    def __init__(self, backend: str | None = None):
        self.backend = (backend or os.getenv("EMBEDDINGS_BACKEND", "local")).lower()
        self.model = None
        if self.backend == "st":
            # Lazy import to avoid downloads in tests
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        if self.backend == "st" and self.model is not None:
            return np.array(self.model.encode(texts, normalize_embeddings=True))
        # fallback: deterministic hash embedding (free + offline)
        vecs = []
        for t in texts:
            h = hashlib.sha256(t.encode("utf-8")).digest()
            # map to fixed 384 dims
            arr = np.frombuffer((h * 12)[:384], dtype=np.uint8).astype(np.float32)
            vec = (arr - 127.5) / 127.5
            vecs.append(vec)
        return np.vstack(vecs)

# ---------------- Pinecone Adapter ----------------
class PineconeAdapter:
    def __init__(self, index_name: str = "rag-index", dim: int = 384):
        self.index_name = index_name
        self.dim = dim
        self.disabled = os.getenv("PINECONE_DISABLED", "0") == "1"
        self._client = None
        self._index = None
        if not self.disabled:
            from pinecone import Pinecone, ServerlessSpec
            self._client = Pinecone(api_key=settings.PINECONE_API_KEY)
            # create or get index
            try:
                self._client.describe_index(self.index_name)
            except Exception as e:
                # Index doesn't exist, create it
                from pinecone import ServerlessSpec
                self._client.create_index(
                    name=self.index_name,
                    dimension=self.dim,
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1"
                    )
                )
            self._index = self._client.Index(self.index_name)

    def upsert(self, vectors: List[Tuple[str, List[float], Dict[str, Any]]], namespace: str = "text"):
        if self.disabled:
            # write to a mock file for tests
            doc_ids = {v[2].get("doc_id", "unknown") for v in vectors}
            for d in doc_ids:
                path = STORAGE / "mock_pinecone" / f"{d}.json"
                existing = []
                if path.exists():
                    existing = json.loads(path.read_text(encoding="utf-8"))
                for _id, vec, meta in vectors:
                    if meta.get("doc_id") == d:
                        existing.append({"id": _id, "vec_len": len(vec), "metadata": meta, "namespace": namespace})
                path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
            return {"mock": True, "count": len(vectors)}
        else:
            self._index.upsert(vectors=[{"id": _id, "values": vec, "metadata": meta} for _id, vec, meta in vectors], namespace=namespace)
            return {"mock": False, "count": len(vectors)}

# ---------------- Chunking ----------------
def simple_chunk(text: str, max_chars: int = 800, overlap: int = 100) -> List[str]:
    text = " ".join(text.split())
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + max_chars, n)
        chunks.append(text[start:end])
        if end == n:
            break
        start = max(0, end - overlap)
    return [c for c in chunks if c.strip()]

# ---------------- Parsing + Rendering ----------------
def parse_pdf(file_path: Path) -> Dict[str, Any]:
    doc = fitz.open(file_path)
    pages = []
    for pno in range(len(doc)):
        page = doc.load_page(pno)
        blocks = page.get_text("blocks")  # (x0,y0,x1,y1, text, block_no, block_type, ...)
        texts = []
        bboxes = []
        for b in blocks:
            txt = (b[4] or "").strip()
            if txt:
                texts.append(txt)
                bboxes.append([float(b[0]), float(b[1]), float(b[2]), float(b[3])])
        pages.append({"page": pno, "text": "\n".join(texts), "bboxes": bboxes})
    return {"page_count": len(doc), "pages": pages}

def render_page_png(file_path: Path, page: int, out_dir: Path) -> Path:
    doc = fitz.open(file_path)
    pg = doc.load_page(page)
    pix = pg.get_pixmap(matrix=fitz.Matrix(2, 2))  # retina-ish
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"p{page+1}.png"
    pix.save(out_path.as_posix())
    return out_path

def _append_corpus(doc_id: str, page: int, chunk_id: str, text: str):
    """Append text chunk to corpus for BM25/Graph retrieval."""
    from pathlib import Path
    import json
    
    cfile = Path("./storage/text_chunks.json")
    cfile.parent.mkdir(parents=True, exist_ok=True)
    
    data = []
    if cfile.exists():
        try:
            data = json.loads(cfile.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            data = []
    
    data.append({
        "id": chunk_id,
        "doc_id": doc_id,
        "page": page,
        "text": text
    })
    
    cfile.write_text(json.dumps(data, indent=2), encoding="utf-8")

def upsert_text_chunks(doc_id: str, parsed: Dict[str, Any], embedder: EmbeddingsAdapter, pinecone: PineconeAdapter):
    vectors = []
    for p in parsed["pages"]:
        page_no = p["page"]
        chunks = simple_chunk(p["text"])
        if not chunks:
            continue
        embs = embedder.embed_texts(chunks).tolist()
        for i, (ch, vec) in enumerate(zip(chunks, embs)):
            cid = f"{doc_id}_p{page_no+1}_c{i+1}"
            meta = {
                "doc_id": doc_id,
                "page": page_no + 1,
                "chunk_index": i + 1,
                "type": "text",
                "source": "upload",
                "text": ch[:1000],  # Store text in metadata (limit to 1000 chars for Pinecone metadata size limits)
            }
            vectors.append((cid, vec, meta))
            # Also append to corpus for BM25/Graph retrieval
            _append_corpus(doc_id, page_no + 1, cid, ch)
    return pinecone.upsert(vectors, namespace="text")

# ---------------- Image Captioning + Embedding ----------------
def extract_images(pdf_path: Path) -> list:
    """Extract images from PDF pages."""
    doc = fitz.open(pdf_path)
    images = []
    for page_index in range(len(doc)):
        for img in doc.get_page_images(page_index):
            xref = img[0]
            base_image = doc.extract_image(xref)
            images.append((page_index, base_image["image"]))
    doc.close()
    return images

class VLMCaptioner:
    def __init__(self):
        self.mock = os.getenv("MOCK_VLM", "1") == "1"
        self.model = None
        self.processor = None
        self.device = None
        if not self.mock:
            try:
                from transformers import BlipProcessor, BlipForConditionalGeneration
                import torch
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
                self.processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
                self.model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base").to(self.device)
            except ImportError:
                # Fallback to mock if transformers not available
                self.mock = True

    def caption(self, image_bytes: bytes) -> str:
        if self.mock or self.model is None:
            return "An illustrative figure from the report showing trends or data."
        try:
            import io
            from PIL import Image
            import torch
            im = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            inputs = self.processor(im, return_tensors="pt").to(self.device)
            out = self.model.generate(**inputs, max_new_tokens=30)
            return self.processor.decode(out[0], skip_special_tokens=True)
        except Exception as e:
            # Fallback to mock caption on error
            return f"An illustrative figure from the report showing trends or data. (Error: {str(e)})"

def upsert_image_chunks(doc_id: str, pdf_path: Path, captioner: VLMCaptioner, embedder: EmbeddingsAdapter, pinecone: PineconeAdapter):
    """Extract, caption, embed, and upsert images to Pinecone."""
    images = extract_images(pdf_path)
    if not images:
        return {"count": 0, "mock": True}
    caps = [captioner.caption(b) for _, b in images]
    embs = embedder.embed_texts(caps).tolist()  # reuse text embedder
    vectors = []
    for (pno, _), cap, vec in zip(images, caps, embs):
        cid = f"{doc_id}_p{pno+1}_img"
        meta = {"doc_id": doc_id, "page": pno + 1, "type": "image", "caption": cap}
        vectors.append((cid, vec, meta))
    return pinecone.upsert(vectors, namespace="image")


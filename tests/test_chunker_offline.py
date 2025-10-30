from apps.api.ingest_utils import simple_chunk

def test_simple_chunk_overlap():
    text = " ".join(["abc"] * 1500)
    chunks = simple_chunk(text, max_chars=100, overlap=20)
    assert len(chunks) > 10
    assert any(len(c) <= 120 for c in chunks)


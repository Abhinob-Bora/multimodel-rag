from fastapi.testclient import TestClient
from apps.api.main import app

client = TestClient(app)

def test_config_summary_has_booleans():
  r = client.get("/config/summary")
  assert r.status_code == 200
  data = r.json()
  for k in ["deepgram", "pinecone", "serper", "groq"]:
      assert k in data
      assert isinstance(data[k], bool)
  assert "storage_path" in data


from config import settings
def test_env_variables_exist():
    assert settings.DEEPGRAM_API_KEY is not None
    assert settings.PINECONE_API_KEY is not None


import importlib

def test_streamlit_module_imports():
    m = importlib.import_module("apps.streamlit.Home")
    assert hasattr(m, "ping_backend")

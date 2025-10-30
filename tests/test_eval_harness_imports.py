"""
Test that evaluation harness modules can be imported.
"""
import importlib

def test_eval_harness_imports():
    """Test evaluation modules can be imported."""
    assert importlib.import_module("evaluation.eval_runner")
    assert importlib.import_module("evaluation.llm_judge")


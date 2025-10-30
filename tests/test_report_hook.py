from pathlib import Path
def test_reports_folder_exists():
    assert (Path("reports")).exists()

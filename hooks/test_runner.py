import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run_pytest():
    """Run pytest and capture a summary dictionary."""
    cmd = ["pytest", "-q", "--maxfail=1", "--disable-warnings", "-r", "A"]
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=env)
    out = proc.stdout + "\n" + proc.stderr

    passed = out.count("PASSED")
    failed = out.count("FAILED")  # simple heuristic
    return {
        "returncode": proc.returncode,
        "output": out,
        "tests_passed": passed,
        "tests_failed": failed,
    }

def list_changed_files():
    try:
        proc = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, cwd=ROOT)
        files = []
        for line in proc.stdout.splitlines():
            parts = line.strip().split()
            if parts:
                files.append(parts[-1])
        return files
    except Exception:
        return []

def main():
    summary = run_pytest()
    changed = list_changed_files()

    print(json.dumps({
        "summary": summary,
        "changed_files": changed
    }, indent=2))

    # exit with pytest code so CI can fail appropriately
    sys.exit(summary["returncode"])

if __name__ == "__main__":
    main()

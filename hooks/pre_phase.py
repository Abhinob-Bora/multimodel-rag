import argparse
import json
import os
import sys
import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_DIRS = [
    "apps/api",
    "apps/streamlit",
    "workers",
    "hooks",
    "reports",
    "tests",
]

def ensure_dirs():
    for d in REQUIRED_DIRS:
        p = ROOT / d
        p.mkdir(parents=True, exist_ok=True)
        (p / ".gitkeep").touch()

def read_plan():
    plan_path = ROOT / "PHASE_PLAN.yaml"
    if not plan_path.exists():
        print("PHASE_PLAN.yaml not found.", file=sys.stderr)
        sys.exit(1)
    with open(plan_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def get_phase(plan, phase_id):
    for ph in plan["phases"]:
        if ph["id"] == phase_id:
            return ph
    print(f"Phase {phase_id} not found in plan.", file=sys.stderr)
    sys.exit(1)

def ensure_env_template():
    env_t = ROOT / ".env.template"
    if env_t.exists():
        return
    env_t.write_text(
        "# === API Keys (Free-Tier Development) ===\n"
        "DEEPGRAM_API_KEY=\n"
        "PINECONE_API_KEY=\n"
        "SERPER_API_KEY=\n"
        "GROQ_API_KEY=\n"
        "\n"
        "# === Optional Local Paths ===\n"
        "STORAGE_PATH=./storage\n",
        encoding="utf-8"
    )

def write_phase_context(phase):
    ctx = ROOT / "reports" / "current_phase.json"
    ctx.write_text(json.dumps(phase, indent=2), encoding="utf-8")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", type=int, required=True)
    args = parser.parse_args()

    ensure_dirs()
    ensure_env_template()
    plan = read_plan()
    phase = get_phase(plan, args.phase)
    write_phase_context(phase)

    print(json.dumps({
        "ok": True,
        "phase": phase["id"],
        "name": phase["name"],
        "goal": phase["goal"],
        "tasks": phase["tasks"],
        "tests": phase.get("tests", [])
    }, indent=2))

if __name__ == "__main__":
    main()

import argparse
import json
import os
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"

def read_current_phase():
    c = REPORTS / "current_phase.json"
    if not c.exists():
        raise FileNotFoundError("reports/current_phase.json not found. Run pre_phase first.")
    return json.loads(c.read_text(encoding="utf-8"))

def write_report(phase_id, name, status, tests_passed, tests_failed, artifacts, key_features, pending_tasks, next_phase, notes, output_text):
    json_report = {
        "phase": phase_id,
        "name": name,
        "status": status,
        "tests_passed": tests_passed,
        "tests_failed": tests_failed,
        "coverage": "",
        "artifacts": artifacts,
        "key_features": key_features,
        "pending_tasks": pending_tasks,
        "next_phase": next_phase,
        "notes": notes,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    (REPORTS / f"phase_{phase_id}.json").write_text(json.dumps(json_report, indent=2), encoding="utf-8")

    md = [
        f"# Phase {phase_id}: {name} — {status}",
        f"**Tests:** {tests_passed} passed, {tests_failed} failed",
        f"**Artifacts:** {', '.join(artifacts) if artifacts else '—'}",
        f"**Key Features:** {', '.join(key_features) if key_features else '—'}",
        f"**Pending:** {', '.join(pending_tasks) if pending_tasks else '—'}",
        f"**Next:** {next_phase if next_phase is not None else '—'}",
        f"**Notes:** {notes or '—'}",
        "",
        "```\n" + (output_text or "") + "\n```"
    ]
    (REPORTS / f"phase_{phase_id}.md").write_text("\n".join(md), encoding="utf-8")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tests-output-json", required=False, help="Path to JSON produced by test_runner (optional)")
    parser.add_argument("--status", default="completed", choices=["completed","failed","partial"])
    parser.add_argument("--artifacts", nargs="*", default=[])
    parser.add_argument("--key-features", nargs="*", default=[])
    parser.add_argument("--pending", nargs="*", default=[])
    parser.add_argument("--next-phase", type=int, default=None)
    parser.add_argument("--notes", default="")
    args = parser.parse_args()

    phase = read_current_phase()
    tests_passed = 0
    tests_failed = 0
    output_text = ""

    if args.tests_output_json and Path(args.tests_output_json).exists():
        data = json.loads(Path(args.tests_output_json).read_text(encoding="utf-8"))
        tests_passed = data.get("summary", {}).get("tests_passed", 0)
        tests_failed = data.get("summary", {}).get("tests_failed", 0)
        output_text = data.get("summary", {}).get("output", "")

    write_report(
        phase_id=phase["id"],
        name=phase["name"],
        status=args.status,
        tests_passed=tests_passed,
        tests_failed=tests_failed,
        artifacts=args.artifacts,
        key_features=args.key_features,
        pending_tasks=args.pending,
        next_phase=args.next_phase,
        notes=args.notes,
        output_text=output_text
    )

    print(json.dumps({"ok": True, "phase": phase["id"], "report": f"reports/phase_{phase['id']}.json"}, indent=2))

if __name__ == "__main__":
    main()

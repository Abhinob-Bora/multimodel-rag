"""
Evaluation harness for running test cases and collecting metrics.
"""
import os
import json
import time
import yaml
import requests
import re
from pathlib import Path
from evaluation.llm_judge import judge_answer

API = os.getenv("API_BASE_URL", "http://localhost:8001")

def contains_required(answer: str, words: list) -> bool:
    """Check if answer contains all required words."""
    return all(w.lower() in answer.lower() for w in words)

def check_citations(citations):
    """Calculate citation precision and recall proxy."""
    # Precision: every citation must be resolvable
    prec = 1.0 if all(
        ("kind" in c and (("page" in c and "doc_id" in c) or "url" in c))
        for c in citations
    ) else 0.0
    
    # Recall proxy: expect at least 1 PDF citation
    rec = 1.0 if any(c.get("kind", "").startswith("pdf") for c in citations) else 0.0
    
    return prec, rec

def run_case(q: str, must_include: list, include_web: bool = True) -> dict:
    """Run a single test case and return metrics."""
    t0 = time.time()
    
    try:
        r = requests.post(
            f"{API}/chat",
            json={"query": q, "include_web": include_web},
            timeout=180
        )
        dt = time.time() - t0
        r.raise_for_status()
        
        out = r.json()
        ans = out.get("answer", "")
        cits = out.get("citations", [])
        
        prec, rec = check_citations(cits)
        judge = judge_answer(q, ans)
        
        return {
            "latency_s": round(dt, 2),
            "answer_len": len(ans),
            "citations": len(cits),
            "citation_precision": prec,
            "citation_recall_proxy": rec,
            "judge": judge,
            "must_include_ok": contains_required(ans, must_include)
        }
    except Exception as e:
        return {
            "error": str(e),
            "latency_s": round(time.time() - t0, 2)
        }

def main():
    """Run evaluation suite."""
    cfg_path = Path("evaluation/cases.yaml")
    
    if not cfg_path.exists():
        print(f"❌ Config file not found: {cfg_path}")
        return
    
    cfg = yaml.safe_load(cfg_path.read_text())
    results = []
    
    print(f"Running evaluation suite: {cfg['meta']['name']}")
    print(f"API Base: {API}\n")
    
    for i, c in enumerate(cfg["cases"], 1):
        print(f"[{i}/{len(cfg['cases'])}] Running: {c['id']}")
        res = run_case(
            c["question"],
            c.get("must_include", []),
            include_web=cfg["meta"]["allow_web"]
        )
        results.append({"id": c["id"], "question": c["question"], **res})
    
    # Save results
    Path("./storage/metrics").mkdir(parents=True, exist_ok=True)
    results_path = Path("./storage/metrics/eval_results.json")
    results_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    
    # Generate markdown report
    lines = ["# Evaluation Results"]
    lines.append(f"\n**Suite:** {cfg['meta']['name']}")
    lines.append(f"**Total Cases:** {len(results)}\n")
    
    for r in results:
        if "error" in r:
            lines.append(f"- **{r['id']}**: ❌ Error: {r['error']}")
        else:
            judge_score = r['judge']['score']
            lines.append(
                f"- **{r['id']}**: "
                f"latency {r['latency_s']}s, "
                f"judge {judge_score:.2f}, "
                f"cites {r['citations']}, "
                f"prec {r['citation_precision']:.2f}, "
                f"recall {r['citation_recall_proxy']:.2f}, "
                f"must_include {r['must_include_ok']}"
            )
    
    # Calculate averages
    valid_results = [r for r in results if "error" not in r]
    if valid_results:
        avg_latency = sum(r['latency_s'] for r in valid_results) / len(valid_results)
        avg_judge = sum(r['judge']['score'] for r in valid_results) / len(valid_results)
        avg_prec = sum(r['citation_precision'] for r in valid_results) / len(valid_results)
        avg_recall = sum(r['citation_recall_proxy'] for r in valid_results) / len(valid_results)
        
        lines.append(f"\n**Averages:**")
        lines.append(f"- Latency: {avg_latency:.2f}s")
        lines.append(f"- Judge Score: {avg_judge:.2f}")
        lines.append(f"- Citation Precision: {avg_prec:.2f}")
        lines.append(f"- Citation Recall: {avg_recall:.2f}")
    
    # Write markdown
    report_path = Path("reports/phase_7_eval.md")
    report_path.write_text("\n".join(lines), encoding="utf-8")
    
    print("\n✅ Evaluation complete!")
    print(f"Results: {results_path}")
    print(f"Report: {report_path}")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()


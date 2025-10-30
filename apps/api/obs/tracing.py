"""
Tracing and metrics collection for observability.
"""
import time
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

METRICS_DIR = Path("./storage/metrics")
METRICS_DIR.mkdir(parents=True, exist_ok=True)
METRICS_FILE = METRICS_DIR / "metrics.jsonl"

class Span:
    """A timing span for a single operation."""
    def __init__(self, name: str, ctx: dict):
        self.name = name
        self.ctx = ctx
        self.start = time.perf_counter()
        self.end = None
        self.ms = None

    def stop(self):
        self.end = time.perf_counter()
        self.ms = round((self.end - self.start) * 1000, 2)
        return self.ms

class Trace:
    """Trace context for a request with multiple spans."""
    def __init__(self, route: str):
        self.route = route
        self.spans = {}
        self.meta: Dict[str, Any] = {"route": route, "ts": datetime.utcnow().isoformat() + "Z"}

    def start(self, name, **ctx):
        self.spans[name] = Span(name, ctx)
        return self.spans[name]

    def stop(self, name):
        if name in self.spans:
            return self.spans[name].stop()
        return None

    def record(self, **kv):
        self.meta.update(kv)

    def write(self):
        """Write trace to metrics file."""
        entry = {
            "route": self.route,
            "spans": {k: v.ms for k, v in self.spans.items()},
            "meta": self.meta
        }
        
        try:
            with METRICS_FILE.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception as e:
            print(f"Warning: Failed to write metrics: {e}")
        
        return entry


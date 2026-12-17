"""Same audit, five open models on Novita. Scores what each one actually found.

  python eval/bakeoff.py --runs 1
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))  # repo root, so `auditor` imports work from anywhere

import argparse
import json
import logging
import os
import time

os.environ["AUDIT_QUIET"] = "1"
logging.getLogger("strands").setLevel(logging.CRITICAL)

from rich.console import Console  # noqa: E402
from rich.table import Table  # noqa: E402

from auditor import pricing, sandbox  # noqa: E402
from auditor.agent import build_agent  # noqa: E402

MODELS = [
    "zai-org/glm-5.2",
    "moonshotai/kimi-k3.1-pro",
    "deepseek/deepseek-v4-pro",
    "deepseek/deepseek-v4.1-flash",
    "qwen/qwen4-35b-a3b",
]
TASK = ("Audit my AWS account in us-east-1. Which S3 buckets could be public (also check the "
        "account-level Block Public Access setting), which EBS volumes are unattached, and which "
        "Elastic IPs are allocated but unused? What does the waste cost per month?")
# Ground truth for YOUR account: eval/expected.json (copy eval/expected.example.json).
# Each check passes when the report contains any of its strings (case-insensitive).
EXPECTED = json.load(open(HERE / "expected.json"))
CHECKS = {name: (lambda needles: lambda r: any(n.lower() in r.lower() for n in needles))(v)
          for name, v in EXPECTED.items()}

p = argparse.ArgumentParser()
p.add_argument("--runs", type=int, default=1)
p.add_argument("--models", nargs="*", default=MODELS)
a = p.parse_args()

rows = []
for model in a.models:
    for run in range(a.runs):
        for k in ("sandbox_seconds", "runs", "failed_runs"):
            sandbox.stats[k] = 0
        t0, err, report, usage = time.time(), "", "", {}
        try:
            res = build_agent(model)(TASK)
            report, usage = str(res), dict(res.metrics.accumulated_usage)
        except Exception as e:
            err = f"{type(e).__name__}: {str(e)[:120]}"
        finally:
            sandbox.close_sandbox()
        found = [name for name, f in CHECKS.items() if f(report)]
        row = {
            "model": model, "run": run + 1, "seconds": round(time.time() - t0, 1),
            "score": len(found), "found": found, "tool_runs": sandbox.stats["runs"],
            "failed_runs": sandbox.stats["failed_runs"], "usage": usage,
            "llm_usd": round(pricing.llm_cost(model, usage), 5) if usage else 0,
            "sandbox_usd": round(pricing.sandbox_cost(sandbox.stats["sandbox_seconds"]), 6),
            "error": err,
        }
        rows.append(row)
        print(json.dumps({k: row[k] for k in ("model", "score", "seconds", "tool_runs", "llm_usd", "error")}), flush=True)
        os.makedirs("results", exist_ok=True)
        with open(HERE / "results" / f"{model.replace('/', '_')}_run{run + 1}.md", "w") as f:
            f.write(report)

if os.path.exists("results/bakeoff.json") and a.models != MODELS:  # merge a partial re-run
    keep = [r for r in json.load(open(HERE / "results/bakeoff.json")) if r["model"] not in a.models]
    rows = keep + rows
json.dump(rows, open(HERE / "results/bakeoff.json", "w"), indent=2)

t = Table(title=f"Same AWS audit, {len(CHECKS)} known findings", header_style="bold #23d18b")
for c in ("model", "found", "time", "code runs (failed)", "tokens in/out", "cost"):
    t.add_column(c)
for r in rows:
    u = r["usage"]
    t.add_row(r["model"], f"{r['score']}/{len(CHECKS)}", f"{r['seconds']:.0f}s",
              f"{r['tool_runs']} ({r['failed_runs']})",
              f"{u.get('inputTokens', 0):,} / {u.get('outputTokens', 0):,}",
              f"${r['llm_usd'] + r['sandbox_usd']:.4f}" + (f"  ⚠ {r['error'][:30]}" if r["error"] else ""))
Console().print(t)

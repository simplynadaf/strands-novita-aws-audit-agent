"""Print the saved bake-off results (eval/results/bakeoff.json) as a table, averaged per model."""
import json
from pathlib import Path
from collections import defaultdict

from rich.console import Console
from rich.table import Table

rows = json.load(open(Path(__file__).resolve().parent / "results/bakeoff.json"))
by = defaultdict(list)
for r in rows:
    by[r["model"]].append(r)

t = Table(title="Same AWS audit on 5 open models on Novita · 5 known findings",
          header_style="bold #23d18b", title_style="bold white")
for c, j in (("model", "left"), ("runs", "right"), ("found (avg)", "right"), ("time (avg)", "right"),
             ("code runs", "right"), ("cost per audit", "right")):
    t.add_column(c, justify=j)
for m, rs in sorted(by.items(), key=lambda kv: sum(r["llm_usd"] + r["sandbox_usd"] for r in kv[1]) / len(kv[1])):
    n = len(rs)
    score = sum(r["score"] for r in rs) / n
    secs = sum(r["seconds"] for r in rs) / n
    runs = sum(r["tool_runs"] for r in rs) / n
    cost = sum(r["llm_usd"] + r["sandbox_usd"] for r in rs) / n
    errs = sum(1 for r in rs if r["error"])
    t.add_row(m, str(n), f"{score:.1f} / 5" + (f"  ({errs} err)" if errs else ""), f"{secs:.0f}s", f"{runs:.1f}", f"${cost:.4f}")
Console().print(t)

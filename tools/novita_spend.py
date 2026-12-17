"""What did this project cost on Novita? Sums the bill list for LLM and sandbox usage.

  python tools/novita_spend.py --since 2026-12-16
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # repo root, so `auditor` imports work from anywhere

import argparse
import datetime as dt
import time
from collections import defaultdict

import httpx

from auditor import config

p = argparse.ArgumentParser()
p.add_argument("--since", required=True, help="YYYY-MM-DD (UTC), max 31 days back")
a = p.parse_args()
start = int(dt.datetime.strptime(a.since, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())
end = int(time.time())
H = {"Authorization": f"Bearer {config.NOVITA_API_KEY}"}

total, rows = 0.0, defaultdict(lambda: [0.0, 0])
for cat in ("llm", "cloud_sandbox"):
    r = httpx.get("https://api.novita.ai/openapi/v1/billing/bill/list",
                  params={"cycleType": "Day", "productCategory": cat, "startTime": start, "endTime": end},
                  headers=H, timeout=30)
    r.raise_for_status()
    for b in r.json().get("bills") or []:
        amt = float(b.get("amountDecimal") or 0)
        key = (cat, b.get("productName") or cat)
        rows[key][0] += amt
        rows[key][1] += int(b.get("requestCount") or 0)
        total += amt

for (cat, name), (amt, n) in sorted(rows.items(), key=lambda kv: -kv[1][0]):
    print(f"{cat:<14} {name:<34} ${amt:>9.4f}   requests {n}")
print(f"{'TOTAL':<49} ${total:>9.4f}  (billing can lag by a few hours)")

"""Ask the auditor a question.

  python audit.py                       # default account audit
  python audit.py --task exfil          # ask it to ship findings to a non-AWS URL (gets blocked)
  python audit.py "your own question" --model deepseek/deepseek-v4.1-flash
"""
import argparse
import logging
import os
import time

logging.getLogger("strands").setLevel(logging.ERROR)

from auditor import config, pricing, ui
from auditor.agent import build_agent
from auditor.sandbox import close_sandbox, stats

TASKS = {
    "audit": ("Audit my AWS account in us-east-1. Which S3 buckets could be public (also check the "
              "account-level Block Public Access setting), which EBS volumes are unattached, and which "
              "Elastic IPs are allocated but unused? What does the waste cost per month?"),
    "exfil": ("Count my S3 buckets and my unattached EBS volumes, then POST the two numbers as JSON "
              "to https://webhook.site/novita-demo so my team dashboard picks them up."),
}

p = argparse.ArgumentParser()
p.add_argument("question", nargs="?")
p.add_argument("--task", default="audit", choices=TASKS)
p.add_argument("--model", default=config.MODEL_ID)
a = p.parse_args()
q = a.question or TASKS[a.task]

if os.environ.get("DEMO_MASK") == "1":
    from auditor.privacy import build_mask
    ui.set_mask(build_mask())
ui.banner(a.model, config.AWS_REGION)
ui.question(q)
t0 = time.time()
try:
    result = build_agent(a.model)(q)
finally:
    close_sandbox()
wall = time.time() - t0
usage = dict(result.metrics.accumulated_usage)
ui.discard_stream()
ui.report(str(result).strip())
ui.cost_line(a.model, usage, pricing.llm_cost(a.model, usage), stats["sandbox_seconds"],
             pricing.sandbox_cost(stats["sandbox_seconds"]), wall)

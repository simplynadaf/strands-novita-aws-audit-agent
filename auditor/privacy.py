"""Build the on-screen mask: account ID and bucket names become neutral placeholders."""
import os

import boto3

KEEP = {b.strip() for b in os.environ.get("DEMO_SHOW_BUCKETS", "").split(",") if b.strip()}


def build_mask() -> dict[str, str]:
    acct = boto3.client("sts").get_caller_identity()["Account"]
    m = {acct: "111122223333"}
    names = sorted(b["Name"] for b in boto3.client("s3").list_buckets()["Buckets"])
    n = 0
    for name in names:
        if name in KEEP:
            continue
        n += 1
        m[name] = f"bucket-{n:02d}"
    return m

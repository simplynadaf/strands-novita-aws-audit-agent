"""Settings, read from ~/novita-ai/.env or the environment."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")  # repo-root .env
load_dotenv(Path(__file__).resolve().parents[2] / ".env")  # fallback: parent folder

NOVITA_API_KEY = os.environ.get("NOVITA_API_KEY", "")
NOVITA_BASE_URL = os.environ.get("NOVITA_BASE_URL", "https://api.novita.ai/openai")
MODEL_ID = os.environ.get("NOVITA_MODEL", "zai-org/glm-5.2")

TEMPLATE_ALIAS = os.environ.get("NOVITA_TEMPLATE", "aws-audit-py")
AUDIT_ROLE_NAME = os.environ.get("AUDIT_ROLE_NAME", "novita-sandbox-audit-readonly")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

# Only AWS endpoints are reachable from the sandbox. Everything else is dropped.
SANDBOX_ALLOW_OUT = ["*.amazonaws.com", "amazonaws.com"]
SANDBOX_DENY_OUT = ["0.0.0.0/0"]
SANDBOX_TIMEOUT_S = 15 * 60  # matches the STS session length
SHOW_UI = os.environ.get("AUDIT_QUIET", "") != "1"

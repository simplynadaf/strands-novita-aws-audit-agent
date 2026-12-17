"""Strands agent on Novita open models that audits AWS through a sandbox."""
from strands import Agent
from strands.models.openai import OpenAIModel

from . import config, ui
from .sandbox import run_python

SYSTEM_PROMPT = """You are an AWS cloud auditor. You answer questions about the user's AWS
account by writing Python (boto3) and running it with the run_python tool.

Rules:
- Never guess. Every number and resource name in your answer must come from tool output.
- Credentials are read-only; do not try to change anything.
- Prefer one or two well-built scripts over many tiny ones. If a script fails, read the
  error, fix it, and try again.
- For costs, use AWS public list prices for the region (say which price) and show the math.
- Finish with a short markdown report: a findings table (severity, resource, why it
  matters), estimated monthly waste, and fix commands the user can run themselves.
  Note anything that may be intentional (for example a website bucket)."""


def _make_handler(model_id: str):
    def _stream(**kw):
        if kw.get("start_event_loop"):
            ui.model_turn(model_id)
        if "data" in kw:
            ui.stream(kw["data"])
    return _stream


# Some models only accept their own sampling settings (Kimi K3.1 Pro returns HTTP 400
# "temperature must be 1" for anything else).
MODEL_PARAMS = {"moonshotai/kimi-k3.1-pro": {"temperature": 1}}


def build_agent(model_id: str | None = None, **kw) -> Agent:
    model_id = model_id or config.MODEL_ID
    model = OpenAIModel(
        client_args={"api_key": config.NOVITA_API_KEY, "base_url": config.NOVITA_BASE_URL},
        model_id=model_id,
        params={"max_tokens": 8192, "temperature": 0.2, **MODEL_PARAMS.get(model_id, {})},
    )
    handler = _make_handler(model_id) if config.SHOW_UI else None
    return Agent(model=model, tools=[run_python], system_prompt=SYSTEM_PROMPT,
                 callback_handler=handler, **kw)

"""Step-by-step checks: model API, template, sandbox, egress block, AWS creds."""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # repo root, so `auditor` imports work from anywhere

from openai import OpenAI

from auditor import config

step = sys.argv[1] if len(sys.argv) > 1 else "llm"

if step == "llm":
    c = OpenAI(api_key=config.NOVITA_API_KEY, base_url=config.NOVITA_BASE_URL)
    r = c.chat.completions.create(model=config.MODEL_ID, max_tokens=50,
                                  messages=[{"role": "user", "content": "Say hello in 5 words."}])
    print(r.model, "|", r.choices[0].message.content, "|", r.usage)

elif step == "sandbox":
    import os

    from rich.console import Console

    from auditor import ui
    from auditor.sandbox import close_sandbox, open_sandbox
    if os.environ.get("DEMO_MASK") == "1":
        from auditor.privacy import build_mask
        ui.set_mask(build_mask())
    con = Console(highlight=False)
    s = open_sandbox()
    checks = [
        ("boto3 installed", "python3 -c 'import boto3; print(boto3.__version__)'"),
        ("AWS identity", "python3 -c 'import boto3; print(boto3.client(\"sts\").get_caller_identity()[\"Arn\"])'"),
        ("example.com", "curl -sS -m 8 -o /dev/null -w '%{http_code}' https://example.com"),
        ("pypi.org", "curl -sS -m 8 -o /dev/null -w '%{http_code}' https://pypi.org"),
    ]
    for name, cmd in checks:
        try:
            r = s.commands.run(cmd, timeout=30)
            con.print(f"  [bold #23d18b]✔ allowed[/]  {name:<16} {ui.mask(r.stdout.strip())}")
        except Exception as e:
            err = (getattr(e, "stderr", "") or str(e)).strip().splitlines()[-1]
            con.print(f"  [bold #ff6b6b]✘ blocked[/]  {name:<16} [grey58]{ui.mask(err)[:90]}[/]")
    close_sandbox()

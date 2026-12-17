"""One locked-down Novita sandbox per agent session, plus the run_python tool."""
import time
import uuid

from novita_sandbox import Sandbox
from strands import tool

from . import aws_creds, config, ui

_sandbox: Sandbox | None = None
_started = 0.0
_runs = 0
stats = {"sandbox_seconds": 0.0, "runs": 0, "failed_runs": 0, "sandbox_id": None}


def open_sandbox() -> Sandbox:
    global _sandbox, _started
    if _sandbox is None:
        t0 = time.time()
        creds = aws_creds.mint_session()
        _sandbox = Sandbox.create(
            template=config.TEMPLATE_ALIAS,
            timeout=config.SANDBOX_TIMEOUT_S,
            envs=creds,
            network={
                "allow_out": config.SANDBOX_ALLOW_OUT,
                "deny_out": config.SANDBOX_DENY_OUT,
                "allow_public_traffic": False,
            },
            metadata={"purpose": "strands-aws-audit"},
            api_key=config.NOVITA_API_KEY,
        )
        _started = time.time()
        stats["sandbox_id"] = _sandbox.sandbox_id
        if config.SHOW_UI:
            ui.sandbox_up(_sandbox.sandbox_id, _started - t0, creds["AWS_CREDS_EXPIRE"])
    return _sandbox


def close_sandbox() -> None:
    global _sandbox
    if _sandbox is not None:
        sid = _sandbox.sandbox_id
        try:
            _sandbox.kill()
        finally:
            stats["sandbox_seconds"] = time.time() - _started
            _sandbox = None
            if config.SHOW_UI:
                ui.killed(sid, stats["sandbox_seconds"])


@tool
def run_python(code: str) -> str:
    """Run a Python 3 script inside an isolated Novita sandbox and return stdout/stderr.

    boto3 is installed and AWS credentials (read-only, 15 minutes) are already in the
    environment, so call boto3.client(...) without passing keys. Print the results you need.

    Args:
        code: A complete Python script.
    """
    sbx = open_sandbox()
    stats["runs"] += 1
    if config.SHOW_UI:
        ui.flush_thinking()
        ui.code(stats["runs"], code)
    path = f"/tmp/agent_{uuid.uuid4().hex[:8]}.py"
    sbx.files.write(path, code)
    t0 = time.time()
    try:
        r = sbx.commands.run(f"python3 {path}", timeout=180)
        out, err, rc = r.stdout, r.stderr, r.exit_code
    except Exception as e:  # non-zero exit raises in the SDK
        out = getattr(e, "stdout", "") or ""
        err = getattr(e, "stderr", "") or str(e)
        rc = getattr(e, "exit_code", 1)
    if rc:
        stats["failed_runs"] += 1
    if config.SHOW_UI:
        ui.result(rc, time.time() - t0, out, err)
    text = f"exit_code: {rc}\n--- stdout ---\n{out[-12000:]}"
    if err:
        text += f"\n--- stderr ---\n{err[-4000:]}"
    return text

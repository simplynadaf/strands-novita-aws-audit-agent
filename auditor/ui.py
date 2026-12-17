"""Terminal presentation: what the viewer sees."""
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
from rich.text import Text

console = Console(highlight=False)

# On-screen privacy for recordings: the agent sees real data, the viewer sees masked names.
_MASK: dict[str, str] = {}


def set_mask(mapping: dict[str, str]) -> None:
    _MASK.clear()
    _MASK.update(dict(sorted(mapping.items(), key=lambda kv: -len(kv[0]))))


def mask(text: str) -> str:
    for real, fake in _MASK.items():
        text = text.replace(real, fake)
    return text
ACCENT = "#23d18b"   # Novita green
MUTED = "grey58"


def banner(model: str, region: str) -> None:
    t = Text()
    t.append("AWS Audit Agent", style=f"bold {ACCENT}")
    t.append("  ·  Strands Agents + Novita AI\n", style="bold white")
    t.append(f"model    {model}\n", style=MUTED)
    t.append(f"region   {region}\n", style=MUTED)
    t.append("sandbox  Firecracker microVM · egress: *.amazonaws.com only · read-only creds (15 min)", style=MUTED)
    console.print(Panel(t, border_style=ACCENT, padding=(0, 2)))


def question(q: str) -> None:
    console.print(Text("\n❯ ", style=f"bold {ACCENT}") + Text(q, style="bold white"))


def sandbox_up(sid: str, secs: float, expires: str) -> None:
    console.print(Text(f"  🔒 sandbox {sid} up in {secs:.1f}s · AWS creds expire {expires[11:16]} UTC",
                       style=ACCENT))


def code(n: int, src: str) -> None:
    lines = src.strip().splitlines()
    shown = "\n".join(lines[:28]) + (f"\n# … {len(lines) - 28} more lines" if len(lines) > 28 else "")
    console.print(Panel(Syntax(shown, "python", theme="monokai", background_color="default",
                               line_numbers=False, word_wrap=True),
                        title=f"[bold]agent-written code #{n}[/] → runs in sandbox",
                        title_align="left", border_style="#7c6cf2", padding=(0, 1)))


def result(exit_code: int, secs: float, out: str, err: str) -> None:
    ok = exit_code == 0
    body = mask((out or "").strip())
    if err.strip():
        body += ("\n" if body else "") + mask(err.strip())
    lines = body.splitlines()
    if len(lines) > 14:
        body = "\n".join(lines[:14]) + f"\n… {len(lines) - 14} more lines"
    console.print(Panel(Text(body or "(no output)", style="white" if ok else "#ff6b6b"),
                        title=f"sandbox {'✔' if ok else '✘'} exit {exit_code} · {secs:.1f}s",
                        title_align="left", border_style=ACCENT if ok else "#ff6b6b", padding=(0, 1)))


_buf: list[str] = []


def model_turn(model: str) -> None:
    console.print(Text(f"  ◌ {model} is thinking…", style=MUTED))


def stream(chunk: str) -> None:
    _buf.append(chunk)


def flush_thinking() -> None:
    """Show what the model said right before it called a tool (its plan), dimmed."""
    txt = " ".join("".join(_buf).split())
    _buf.clear()
    if txt:
        txt = mask(txt)
        console.print(Text(f"  💭 {txt[:400]}{'…' if len(txt) > 400 else ''}", style="italic " + MUTED))


def discard_stream() -> None:
    _buf.clear()


def report(md: str) -> None:
    console.print()
    console.print(Panel(Markdown(mask(md)), title="[bold]audit report[/]", title_align="left",
                        border_style=ACCENT, padding=(1, 2)))


def cost_line(model: str, usage: dict, llm_usd: float, sbx_s: float, sbx_usd: float, wall: float) -> None:
    t = Text("\n  💸 ", style="bold")
    t.append(f"{usage.get('inputTokens', 0):,} in / {usage.get('outputTokens', 0):,} out tokens on {model} = ${llm_usd:.4f}",
             style="bold white")
    t.append(f"   ·   sandbox {sbx_s:.0f}s = ${sbx_usd:.5f}", style="bold white")
    t.append(f"   ·   total ${llm_usd + sbx_usd:.4f} in {wall:.0f}s", style=f"bold {ACCENT}")
    console.print(t)


def killed(sid: str, secs: float) -> None:
    console.print(Text(f"  🧹 sandbox {sid} killed after {secs:.0f}s, nothing left running", style=MUTED))

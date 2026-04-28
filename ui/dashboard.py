"""
FRIDAY 2.0 — Rich Terminal Dashboard
======================================
Live status panel displayed in the terminal while FRIDAY runs.
Uses the `rich` library for a polished HUD.
"""

import threading
import time
from datetime import datetime

from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box


# ── Status colours & labels ─────────────────────────────────────────────────
_STATUS_MAP = {
    "standby":   ("dim white",  "⏸  STANDBY   — Say 'Friday' to wake me"),
    "listening": ("bold cyan",  "🎙  LISTENING — Speak now…"),
    "thinking":  ("bold yellow","🧠  THINKING  — Processing your request…"),
    "speaking":  ("bold green", "🔊  SPEAKING  — Playing response…"),
    "active":    ("bold blue",  "✅  ACTIVE    — Conversation started"),
    "waiting":   ("bold white", "⌛  WAITING   — Waiting for you…"),
    "sleeping":  ("dim cyan",   "💤  SLEEPING  — Returning to standby…"),
    "error":     ("bold red",   "❌  ERROR     — Something went wrong"),
}


class Dashboard:
    """
    Thread-safe live terminal dashboard.

    Usage:
        dash = Dashboard()
        dash.start()
        dash.set_status("listening")
        dash.log("You said: hello")
        dash.stop()
    """

    def __init__(self):
        self._console = Console()
        self._status = "standby"
        self._log_lines: list[str] = []
        self._lock = threading.Lock()
        self._live: Live | None = None
        self._thread: threading.Thread | None = None
        self._running = False

    # ── Public API ──────────────────────────────────────────────────────────

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._render_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def set_status(self, status: str):
        with self._lock:
            self._status = status

    def log(self, message: str):
        ts = datetime.now().strftime("%H:%M:%S")
        with self._lock:
            self._log_lines.append(f"[dim]{ts}[/dim] {message}")
            # Keep last 12 lines
            if len(self._log_lines) > 12:
                self._log_lines = self._log_lines[-12:]

    # ── Rendering ───────────────────────────────────────────────────────────

    def _build_panel(self) -> Panel:
        with self._lock:
            status = self._status
            logs = list(self._log_lines)

        colour, label = _STATUS_MAP.get(status, ("white", f"  {status.upper()}"))

        # Header
        now = datetime.now().strftime("%A, %d %B %Y  •  %I:%M:%S %p")
        header = Text()
        header.append("  F·R·I·D·A·Y  ", style="bold white on #1a1a2e")
        header.append("  2.0  ", style="bold #00d4ff on #1a1a2e")

        # Status line
        status_text = Text()
        status_text.append(f"\n  {label}\n", style=colour)

        # Divider
        divider = Text("  " + "─" * 54, style="dim #444")

        # Log lines
        log_text = Text()
        for line in logs:
            log_text.append_text(Text.from_markup(f"\n  {line}"))

        body = Text.assemble(header, "\n", status_text, divider, log_text, "\n")

        return Panel(
            body,
            title=f"[bold #00d4ff]● FRIDAY ASSISTANT[/]",
            subtitle=f"[dim]{now}[/]",
            border_style="#00d4ff",
            box=box.DOUBLE_EDGE,
            padding=(0, 1),
        )

    def _render_loop(self):
        with Live(
            self._build_panel(),
            console=self._console,
            refresh_per_second=4,
            screen=False,
        ) as live:
            self._live = live
            while self._running:
                try:
                    live.update(self._build_panel())
                except Exception:
                    pass
                time.sleep(0.25)

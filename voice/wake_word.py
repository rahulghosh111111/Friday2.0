"""
FRIDAY 2.0 — Wake Word Engine
===============================
Passively monitors the mic for the wake word (default: "friday").
When detected, fires the on_wake callback and pauses until re-enabled.
"""

import threading
from typing import Callable

import config
from voice.listener import stream_wake_word


class WakeWordEngine:
    """
    Runs a background thread that listens for the wake word.

    Usage:
        engine = WakeWordEngine(on_wake=my_callback)
        engine.start()
        ...
        engine.stop()
    """

    def __init__(self, on_wake: Callable[[], None]):
        self._on_wake = on_wake
        self._stop_event = threading.Event()
        self._paused = threading.Event()   # set = paused
        self._thread: threading.Thread | None = None

    # ── Public controls ────────────────────────────────────────────────────

    def start(self):
        """Start the passive listening thread."""
        self._stop_event.clear()
        self._paused.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def pause(self):
        """Pause wake-word detection (while FRIDAY is actively conversing)."""
        self._paused.set()

    def resume(self):
        """Resume wake-word detection."""
        self._paused.clear()

    def stop(self):
        """Permanently stop the engine."""
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=3)

    # ── Internal ───────────────────────────────────────────────────────────

    def _run(self):
        def _on_text(text: str):
            if self._paused.is_set():
                return
            wake = config.WAKE_WORD.lower()
            if wake in text:
                self._paused.set()          # prevent re-trigger
                self._on_wake()             # hand off to conversation loop
                # resume is called by the loop when it exits

        stream_wake_word(_on_text, self._stop_event)

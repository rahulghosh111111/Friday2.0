"""
FRIDAY 2.0 — Continuous Conversation Loop
==========================================
After the wake word fires, this module takes over:

  Loop:
    1. Listen  →  STT
    2. Check for sleep command  →  exit if found
    3. Send to LLM  →  get reply
    4. Speak reply (blocking)
    5. Repeat immediately

Runs in a dedicated thread so the wake-word engine stays unblocked.
"""

import threading
from typing import Callable, Optional

import config
from voice.listener import transcribe_once
from voice import tts
from brain.llm_client import LLMClient
from brain.memory import ConversationMemory


class ConversationLoop:
    """
    Manages a multi-turn voice conversation session.

    Args:
        llm        : LLMClient instance
        status_cb  : optional callable(str) to push status strings to the UI
        on_done    : called when the session ends (so WakeWordEngine can resume)
    """

    def __init__(
        self,
        llm: LLMClient,
        status_cb: Optional[Callable[[str], None]] = None,
        on_done: Optional[Callable[[], None]] = None,
    ):
        self._llm = llm
        self._status_cb = status_cb or (lambda s: None)
        self._on_done = on_done or (lambda: None)
        self._thread: threading.Thread | None = None

    # ── Public API ─────────────────────────────────────────────────────────

    def start(self):
        """Spawn the conversation thread and return immediately."""
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def join(self, timeout: float = None):
        if self._thread:
            self._thread.join(timeout=timeout)

    # ── Core loop ──────────────────────────────────────────────────────────

    def _run(self):
        self._status_cb("active")
        tts.speak(config.WAKE_GREET)

        while True:
            # ── 1. Listen ──────────────────────────────────────────────────
            self._status_cb("listening")
            user_text = transcribe_once(
                timeout=config.COMMAND_TIMEOUT,
                silence_sec=config.SILENCE_TIMEOUT,
                status_cb=self._status_cb,
            )

            if not user_text:
                # Heard nothing — give a gentle prompt, try once more
                self._status_cb("waiting")
                tts.speak("I didn't catch that. Go ahead.")
                user_text = transcribe_once(
                    timeout=config.COMMAND_TIMEOUT,
                    silence_sec=config.SILENCE_TIMEOUT,
                )
                if not user_text:
                    tts.speak("I'll go back to standby. Just say my name when you need me.")
                    break

            self._log(f"[YOU]    {user_text}")

            # ── 2. Sleep check ─────────────────────────────────────────────
            if self._is_sleep_cmd(user_text):
                self._status_cb("sleeping")
                self._log(f"[FRIDAY] {config.SLEEP_REPLY}")
                tts.speak(config.SLEEP_REPLY)
                break

            # ── 3. LLM ────────────────────────────────────────────────────
            self._status_cb("thinking")
            reply = self._llm.ask(user_text)
            self._log(f"[FRIDAY] {reply}")

            # ── 4. Speak (blocks until done) ──────────────────────────────
            self._status_cb("speaking")
            tts.speak(reply)

            # ── 5. Back to top immediately ────────────────────────────────

        self._status_cb("standby")
        self._on_done()

    # ── Helpers ────────────────────────────────────────────────────────────

    @staticmethod
    def _is_sleep_cmd(text: str) -> bool:
        t = text.lower()
        return any(phrase in t for phrase in config.SLEEP_PHRASES)

    @staticmethod
    def _log(msg: str):
        print(msg, flush=True)

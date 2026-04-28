"""
FRIDAY 2.0 — Main Entry Point
===============================
Run with:   python main.py

What happens:
  1. Dashboard starts in terminal
  2. Vosk model downloads (first run only)
  3. Gemini LLM client initialises
  4. Wake-word engine starts listening passively
  5. You say "Friday" → conversation begins
  6. Say "go to sleep" → back to standby
  7. Ctrl+C → clean shutdown
"""

import signal
import sys
import threading

from ui.dashboard import Dashboard
from voice.wake_word import WakeWordEngine
from voice.conversation_loop import ConversationLoop
from brain.memory import ConversationMemory
from brain.llm_client import LLMClient
import config


# ── Globals ─────────────────────────────────────────────────────────────────
dash = Dashboard()
memory = ConversationMemory(max_turns=20)
llm: LLMClient | None = None
wake_engine: WakeWordEngine | None = None
_active_loop: ConversationLoop | None = None
_shutdown = threading.Event()


# ── Wake word callback ───────────────────────────────────────────────────────
def on_wake():
    """Called by WakeWordEngine when wake word is detected."""
    global _active_loop

    dash.set_status("active")
    dash.log("[WAKE] Wake word detected — starting conversation")

    def on_loop_done():
        """Called when the conversation loop exits — resume passive listening."""
        dash.set_status("standby")
        dash.log("[STANDBY] Session ended — listening for wake word…")
        if wake_engine:
            wake_engine.resume()

    _active_loop = ConversationLoop(
        llm=llm,
        status_cb=_on_status,
        on_done=on_loop_done,
    )
    _active_loop.start()


def _on_status(status: str):
    dash.set_status(status)


# ── Shutdown handler ─────────────────────────────────────────────────────────
def _shutdown_handler(sig, frame):
    print("\n\n[FRIDAY] Shutting down gracefully…")
    _shutdown.set()
    if wake_engine:
        wake_engine.stop()
    dash.stop()
    sys.exit(0)


signal.signal(signal.SIGINT, _shutdown_handler)
if hasattr(signal, "SIGTERM"):
    signal.signal(signal.SIGTERM, _shutdown_handler)


# ── Boot sequence ────────────────────────────────────────────────────────────
def main():
    global llm, wake_engine

    # 1. Start the dashboard
    dash.start()
    dash.set_status("standby")
    dash.log("[BOOT] FRIDAY 2.0 starting up…")

    # 2. Initialise LLM (validates API key)
    dash.log("[BOOT] Connecting to Gemini LLM…")
    try:
        llm = LLMClient(memory)
        dash.log("[BOOT] ✅ Gemini ready")
    except RuntimeError as e:
        dash.set_status("error")
        dash.log(str(e))
        print(e)
        sys.exit(1)

    # 3. Vosk model (auto-downloads on first run)
    dash.log("[BOOT] Loading Vosk speech model (first run downloads ~40 MB)…")
    from voice.listener import _get_model  # triggers model load/download
    _get_model()
    dash.log("[BOOT] ✅ Vosk STT ready")

    # 4. Wake word engine
    wake_engine = WakeWordEngine(on_wake=on_wake)
    wake_engine.start()
    dash.log(f"[BOOT] ✅ Listening for wake word: '{config.WAKE_WORD}'")
    dash.log("[BOOT] ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    dash.log("[BOOT]  Say  👉  'FRIDAY'  to start talking")
    dash.log("[BOOT]  Say  👉  'go to sleep' / 'dismissed'  to end session")
    dash.log("[BOOT]  Press  👉  Ctrl+C  to quit")
    dash.log("[BOOT] ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    # 5. Block forever until Ctrl+C
    _shutdown.wait()


if __name__ == "__main__":
    main()

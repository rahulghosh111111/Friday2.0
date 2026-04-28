"""
FRIDAY 2.0 — Text-to-Speech Engine
=====================================
Uses Microsoft edge-tts for very human-sounding neural voices.
Audio is rendered to a temp MP3 file and played via playsound3.
"""

import asyncio
import os
import tempfile
import threading

import edge_tts

import config

# One lock — only one utterance plays at a time
_tts_lock = threading.Lock()


def _run_async(coro):
    """Run an async coroutine in a fresh event loop (works in any thread)."""
    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(coro)
    finally:
        loop.close()


async def _synthesise(text: str, out_path: str):
    """Generate speech audio via edge-tts and save to out_path."""
    communicate = edge_tts.Communicate(
        text=text,
        voice=config.TTS_VOICE,
        rate=config.TTS_RATE,
        pitch=config.TTS_PITCH,
    )
    await communicate.save(out_path)


def speak(text: str):
    """
    Convert text → speech and BLOCK until playback is complete.
    Thread-safe — only one utterance plays at a time.
    """
    if not text or not text.strip():
        return

    with _tts_lock:
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        tmp.close()
        try:
            _run_async(_synthesise(text, tmp.name))
            # playsound3 blocks until done
            from playsound3 import playsound
            playsound(tmp.name)
        finally:
            try:
                os.unlink(tmp.name)
            except OSError:
                pass


def stop():
    """Stop speech playback (best-effort — playsound3 is blocking)."""
    pass  # playsound3 is synchronous; caller must run speak() in a thread to interrupt

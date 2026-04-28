"""
FRIDAY 2.0 — Microphone Listener (Vosk STT)
=============================================
Records from the default mic and transcribes speech to text
using the local Vosk model (fully offline).
"""

import json
import queue
import threading
import time
from typing import Optional

import numpy as np
import sounddevice as sd
import vosk

import config
from voice.model_manager import ensure_model

# ── Singleton Vosk model (loaded once) ─────────────────────────────────────
_model: Optional[vosk.Model] = None
_model_lock = threading.Lock()


def _get_model() -> vosk.Model:
    global _model
    with _model_lock:
        if _model is None:
            vosk.SetLogLevel(-1)   # suppress noisy Vosk logs
            model_path = ensure_model()
            _model = vosk.Model(model_path)
    return _model


def _silence_level(audio_chunk: np.ndarray) -> float:
    """Return RMS amplitude of a raw audio chunk."""
    return float(np.sqrt(np.mean(audio_chunk.astype(np.float32) ** 2)))


# ── Public API ──────────────────────────────────────────────────────────────

def transcribe_once(
    timeout: float = 8.0,
    silence_sec: float = 2.5,
    silence_threshold: float = 200.0,
    status_cb=None,
) -> str:
    """
    Open the mic, record until silence or timeout, return transcribed text.

    Args:
        timeout          : hard cutoff in seconds
        silence_sec      : consecutive silence seconds to auto-stop
        silence_threshold: RMS below this = silence
        status_cb        : optional callable(str) for UI status updates
    Returns:
        Lowercased transcript string (empty string if nothing heard).
    """
    model = _get_model()
    rec = vosk.KaldiRecognizer(model, config.SAMPLE_RATE)

    audio_q: queue.Queue[bytes] = queue.Queue()

    def _callback(indata, frames, time_info, status):
        audio_q.put(bytes(indata))

    transcript = ""
    deadline = time.monotonic() + timeout
    last_speech = time.monotonic()

    if status_cb:
        status_cb("listening")

    with sd.RawInputStream(
        samplerate=config.SAMPLE_RATE,
        channels=config.CHANNELS,
        dtype="int16",
        blocksize=config.BLOCK_SIZE,
        callback=_callback,
    ):
        while time.monotonic() < deadline:
            try:
                data = audio_q.get(timeout=0.1)
            except queue.Empty:
                continue

            # Silence detection
            arr = np.frombuffer(data, dtype=np.int16)
            rms = _silence_level(arr)
            if rms > silence_threshold:
                last_speech = time.monotonic()
            elif time.monotonic() - last_speech > silence_sec:
                break   # enough silence — stop recording

            if rec.AcceptWaveform(data):
                res = json.loads(rec.Result())
                partial_text = res.get("text", "").strip()
                if partial_text:
                    transcript += " " + partial_text

        # Grab any remaining partial result
        final = json.loads(rec.FinalResult())
        partial_text = final.get("text", "").strip()
        if partial_text:
            transcript += " " + partial_text

    return transcript.strip().lower()


def stream_wake_word(callback, stop_event: threading.Event):
    """
    Continuously stream audio, call callback(text) whenever speech is detected.
    Runs until stop_event is set.
    Used by the wake-word engine.
    """
    model = _get_model()
    rec = vosk.KaldiRecognizer(model, config.SAMPLE_RATE)
    audio_q: queue.Queue[bytes] = queue.Queue()

    def _cb(indata, frames, time_info, status):
        audio_q.put(bytes(indata))

    with sd.RawInputStream(
        samplerate=config.SAMPLE_RATE,
        channels=config.CHANNELS,
        dtype="int16",
        blocksize=config.BLOCK_SIZE,
        callback=_cb,
    ):
        while not stop_event.is_set():
            try:
                data = audio_q.get(timeout=0.2)
            except queue.Empty:
                continue

            if rec.AcceptWaveform(data):
                res = json.loads(rec.Result())
                text = res.get("text", "").strip().lower()
                if text:
                    callback(text)

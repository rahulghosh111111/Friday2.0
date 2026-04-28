"""
FRIDAY 2.0 — Vosk Model Manager
Auto-downloads the small English Vosk model on first run.
"""

import os
import zipfile
import urllib.request
import sys
from pathlib import Path

import config


def _progress(block_num, block_size, total_size):
    downloaded = block_num * block_size
    pct = min(downloaded / total_size * 100, 100)
    bar = int(pct / 2)
    sys.stdout.write(f"\r  [{'█' * bar}{'░' * (50 - bar)}] {pct:.1f}%")
    sys.stdout.flush()


def ensure_model() -> str:
    """Return path to Vosk model dir, downloading if necessary."""
    model_dir = Path(config.VOSK_MODEL_DIR)
    if model_dir.exists():
        return str(model_dir)

    print(f"\n[FRIDAY] Vosk model not found. Downloading (~40 MB)…")
    model_dir.parent.mkdir(parents=True, exist_ok=True)
    zip_path = model_dir.parent / "vosk_model.zip"

    urllib.request.urlretrieve(config.VOSK_MODEL_URL, zip_path, reporthook=_progress)
    print("\n[FRIDAY] Extracting model…")

    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(model_dir.parent)

    zip_path.unlink(missing_ok=True)
    print(f"[FRIDAY] Model ready at: {model_dir}\n")
    return str(model_dir)

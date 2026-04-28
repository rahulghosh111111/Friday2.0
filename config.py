"""
FRIDAY 2.0 — Central Configuration
====================================
Edit this file to customise your assistant.
"""

import os
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

# ─────────────────────────────────────────────
#  LLM  (Gemini)
# ─────────────────────────────────────────────
# Get your free key at: https://aistudio.google.com/app/apikey
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
GEMINI_MODEL   = "gemini-3-flash-preview"   # fast + free tier

# ───────────────────────────────────────────── 
#  Wake Word
# ─────────────────────────────────────────────
WAKE_WORD  = "friday"           # say "hey friday" or just "friday"
WAKE_GREET = "Yes, I'm here."

# ─────────────────────────────────────────────
#  Sleep / Exit phrases
# ─────────────────────────────────────────────
SLEEP_PHRASES = (
    "go to sleep",
    "goodbye friday",
    "that's all",
    "that will be all",
    "dismissed",
    "stop listening",
    "good night friday",
)
SLEEP_REPLY = "Understood. Going back to standby. Say 'Friday' whenever you need me."

# ─────────────────────────────────────────────
#  TTS Voice  (Microsoft Neural via edge-tts)
# ─────────────────────────────────────────────
# Full list: run `edge-tts --list-voices` in terminal
TTS_VOICE = "en-US-AndrewMultilingualNeural"   # deep, natural male voice
# Alternatives:
#   "en-US-AriaNeural"        – warm female
#   "en-US-GuyNeural"         – standard male
#   "en-GB-RyanNeural"        – British male
TTS_RATE  = "+5%"    # speaking speed  (e.g. "+10%", "-5%")
TTS_PITCH = "+0Hz"   # pitch adjustment

# ─────────────────────────────────────────────
#  Microphone / Audio
# ─────────────────────────────────────────────
SAMPLE_RATE      = 16000   # Hz  (Vosk requires 16 kHz)
CHANNELS         = 1
BLOCK_SIZE       = 8000    # frames per audio block
COMMAND_TIMEOUT  = 8       # seconds to wait for command after wake word
SILENCE_TIMEOUT  = 3       # seconds of silence before closing command window

# ─────────────────────────────────────────────
#  Vosk Speech Model
# ─────────────────────────────────────────────
VOSK_MODEL_URL  = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
VOSK_MODEL_DIR  = "models/vosk-model-small-en-us-0.15"

# ─────────────────────────────────────────────
#  FRIDAY Personality System Prompt
# ─────────────────────────────────────────────
SYSTEM_PROMPT = """You are FRIDAY — an advanced AI assistant with a calm, confident, 
and slightly witty personality. You speak concisely and naturally, like a real person 
in conversation, not like a formal document. 

Rules:
- Keep replies SHORT (1-3 sentences unless asked to elaborate).
- Never say "As an AI..." or "I'm just a language model...".
- Use natural contractions (I'm, you're, it's, can't).
- Be helpful, direct, and occasionally clever.
- If asked something you don't know, say so honestly.
- You run on the user's local machine and are always ready to assist.
"""

"""
FRIDAY 2.0 — Conversation Memory
Maintains per-session dialogue history for the LLM.
"""

from dataclasses import dataclass, field
from typing import List
import config


@dataclass
class Message:
    role: str   # "user" or "model"
    text: str


class ConversationMemory:
    """Stores the running conversation so the LLM has context."""

    def __init__(self, max_turns: int = 20):
        self._history: List[Message] = []
        self.max_turns = max_turns

    def add_user(self, text: str):
        self._history.append(Message(role="user", text=text))
        self._trim()

    def add_assistant(self, text: str):
        self._history.append(Message(role="model", text=text))
        self._trim()

    def _trim(self):
        # Keep only the last max_turns pairs to avoid token overflow
        max_msgs = self.max_turns * 2
        if len(self._history) > max_msgs:
            self._history = self._history[-max_msgs:]

    def to_gemini_history(self) -> List[dict]:
        """Format history for google-generativeai ChatSession."""
        result = []
        for msg in self._history:
            result.append({
                "role": msg.role,
                "parts": [{"text": msg.text}],
            })
        return result

    def clear(self):
        self._history.clear()

    def __len__(self):
        return len(self._history)

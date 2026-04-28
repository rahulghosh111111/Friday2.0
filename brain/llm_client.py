"""
FRIDAY 2.0 — LLM Client (Google Gemini)
=========================================
Sends conversation history + user message to Gemini,
returns the text reply.
"""

from google import genai
from brain.memory import ConversationMemory
import config


class LLMClient:
    def __init__(self, memory: ConversationMemory):
        # We allow empty key if it's set in environment as per user snippet
        api_key = config.GEMINI_API_KEY or None
        
        try:
            self._client = genai.Client(api_key=api_key)
        except Exception as e:
            raise RuntimeError(
                f"\n\n[FRIDAY] ❌ Could not initialise Gemini client: {e}\n"
                "Check your API key in config.py or GEMINI_API_KEY environment variable."
            )

        self._memory = memory
        self._chat = None
        self._reset_session()

    def _reset_session(self):
        """Create a fresh chat session with current memory history."""
        self._chat = self._client.chats.create(
            model=config.GEMINI_MODEL,
            config={
                "system_instruction": config.SYSTEM_PROMPT,
            },
            history=self._memory.to_gemini_history()
        )

    def ask(self, user_text: str) -> str:
        """Send user_text, return FRIDAY's reply as a string."""
        try:
            self._memory.add_user(user_text)
            response = self._chat.send_message(user_text)
            reply = response.text.strip()
            self._memory.add_assistant(reply)
            return reply
        except Exception as e:
            return f"I ran into an issue: {e}"

    def reset(self):
        """Clear memory and start fresh."""
        self._memory.clear()
        self._reset_session()

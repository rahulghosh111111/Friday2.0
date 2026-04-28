# 🎙️ FRIDAY 2.0 — Your Advanced Voice Assistant

**FRIDAY 2.0** (Female Replacement Intelligent Digital Assistant Youth) is a powerful, locally-running voice assistant inspired by Iron Man's legendary AI. It features high-quality neural text-to-speech, fast local speech recognition, and intelligent conversational capabilities powered by Google Gemini.

---

## ✨ Features

- **Continuous Conversation**: No need to repeat the wake word for every turn. Once active, FRIDAY stays with you until dismissed.
- **Human-Like Neural Voice**: Uses Microsoft Azure's advanced neural voices (via `edge-tts`) for incredibly natural speech.
- **Fast Local STT**: Offline speech-to-text using Vosk, ensuring low latency and privacy.
- **Smart Brain**: Powered by `gemini-3-flash-preview` for witty, concise, and intelligent responses.
- **Terminal Dashboard**: A sleek, interactive terminal UI (using `rich`) to monitor status and logs in real-time.

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9 or higher
- A microphone and speakers

### 2. Installation
Clone the repository and install the dependencies:
```bash
# Clone the repository (if applicable)
# git clone <repository-url>
# cd Friday2.0

# Install required packages
pip install -r requirements.txt
```

### 3. Configuration
1.  **Get an API Key**: Obtain a free Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey).
2.  **Set up Environment Variables**: Open the `.env` file and paste your key:
    ```env
    GEMINI_API_KEY=your_actual_api_key_here
    ```

### 4. Running FRIDAY
Simply run the main script:
```bash
python main.py
```

---

## 🗣️ How to Use

1.  **Wake Up**: Say **"Friday"** to activate the assistant.
2.  **Talk**: Ask questions, give commands, or just chat. FRIDAY will listen for your next turn automatically.
3.  **Standby**: Say **"Go to sleep"**, **"Dismissed"**, or **"That's all"** to put FRIDAY back into passive listening mode.
4.  **Exit**: Press `Ctrl+C` in the terminal to shut down gracefully.

---

## 🛠️ Customization

You can customize FRIDAY's personality, voice, and behavior in `config.py`:
- **Voice**: Change `TTS_VOICE` to any voice listed in `edge-tts --list-voices`.
- **Wake Word**: Change `WAKE_WORD` to whatever you want to call your assistant.
- **Personality**: Adjust the `SYSTEM_PROMPT` to change how FRIDAY talks (e.g., make her more formal, more sarcastic, etc.).

---

## 📦 Project Structure

- `main.py`: The heart of the application.
- `config.py`: Central configuration for all modules.
- `brain/`: LLM logic and conversation memory.
- `voice/`: Wake word detection, speech-to-text (STT), and text-to-speech (TTS).
- `ui/`: Terminal dashboard implementation.
- `.env`: (Private) Stores your API keys.

---

## ⚖️ License
This project is for educational purposes. All credits for the character "FRIDAY" go to Marvel Studios.

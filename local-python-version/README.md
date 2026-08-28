# Voice Chatbot (free stack)

A voice assistant with wake-word detection, a local LLM, and natural TTS — no paid APIs.

| Piece       | Tool              | Cost | Notes |
|-------------|-------------------|------|-------|
| Wake word   | openwakeword      | Free | Runs fully offline |
| Speech-to-text | Google (via `SpeechRecognition`) | Free | Unofficial endpoint — internet required, may rate-limit under heavy use |
| LLM         | Ollama + llama3   | Free | Fully offline, private, needs ~8GB+ RAM |
| Text-to-speech | edge-tts       | Free | Unofficial endpoint — internet required |

## Setup

1. **Install Ollama**: https://ollama.com/download, then pull the model:
   ```bash
   ollama pull llama3
   ```
   (~4.7GB download, one-time. Make sure Ollama is running before you start the bot.)

2. **Install Python packages**:
   ```bash
   pip install -r requirements.txt
   ```
   `pyaudio` commonly fails to build on Windows. If it does:
   ```bash
   pip install pipwin
   pipwin install pyaudio
   ```

3. **Run it**:
   ```bash
   python voice_bot.py
   ```

4. Say **"Hey Jarvis"** (the wake word), wait for "Yes?", then speak your request. Say "quit", "exit", or "goodbye" to end the session.

## Known limitations / things to tune

- **Wake word**: openwakeword doesn't ship a "Hey Bot" model out of the box. `hey_jarvis` is used as a stand-in. You can train a custom wake word for free using openwakeword's training notebook if you want something else.
- **Sentence-splitting for streaming TTS** is a simple regex on punctuation — abbreviations (e.g. "Mr.") can cause an early, slightly awkward flush. Fine for casual use, not bulletproof.
- **Both STT and TTS need internet** even though the LLM is local — they call free but unofficial Google/Microsoft endpoints. Not a fully offline assistant. If you want offline-everything later, swap `recognize_google` for local Whisper and `edge-tts` for a local engine like Piper — both free, just heavier to set up.
- First reply after a wake word can take a few seconds while Ollama loads the model into memory (only the *first* call after Ollama starts — subsequent replies are faster).

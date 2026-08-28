"""
Free, local voice assistant.

Stack (all $0):
  - Wake word:  openwakeword   (offline, no account)
  - STT:        Google's free web speech endpoint via SpeechRecognition
                (unofficial/unrated for production, but free and no key)
  - LLM:        Ollama running llama3 locally (fully offline, private)
  - TTS:        edge-tts       (free neural voices, needs internet)

Setup (see README.md for full details):
  1. Install Ollama, then:  ollama pull llama3
  2. pip install -r requirements.txt
  3. python voice_bot.py
  4. Say "Hey Jarvis" (the wake word), then speak your request.
"""

import asyncio
import os
import re
import tempfile

import numpy as np
import pyaudio
import speech_recognition as sr
from ollama import chat
from openwakeword.model import Model as WakeWordModel
from playsound import playsound
import edge_tts

# ---------- Config ----------
LLM_MODEL = "llama3"
TTS_VOICE = "en-GB-SoniaNeural"   # free edge-tts voice; browse others with `edge-tts --list-voices`
WAKE_WORD_MODEL = "hey_jarvis"    # openwakeword pretrained model (no "hey bot" built in — see README)
WAKE_THRESHOLD = 0.5
WAKE_CHUNK = 1280                 # openwakeword requires 80ms frames at 16kHz
WAKE_RATE = 16000

recognizer = sr.Recognizer()
messages = [
    {"role": "system", "content": "You are a friendly, helpful voice assistant. Keep replies concise."}
]


# ---------- Wake word ----------
def wait_for_wake_word():
    """Block until the wake word is heard, using a dedicated raw mic stream."""
    oww = WakeWordModel(wakeword_models=[WAKE_WORD_MODEL])
    audio = pyaudio.PyAudio()
    stream = audio.open(
        format=pyaudio.paInt16, channels=1, rate=WAKE_RATE,
        input=True, frames_per_buffer=WAKE_CHUNK,
    )
    print(f"\n(listening for wake word '{WAKE_WORD_MODEL}'...)")
    try:
        while True:
            pcm = np.frombuffer(stream.read(WAKE_CHUNK, exception_on_overflow=False), dtype=np.int16)
            prediction = oww.predict(pcm)
            if any(score > WAKE_THRESHOLD for score in prediction.values()):
                return
    finally:
        # closed before STT/TTS run so they don't fight over the audio device
        stream.stop_stream()
        stream.close()
        audio.terminate()


# ---------- Speech-to-text ----------
def listen():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening...")
        try:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)
        except sr.WaitTimeoutError:
            return None
    try:
        text = recognizer.recognize_google(audio)
        print(f"You: {text}")
        return text
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
        return None
    except sr.RequestError:
        speak("Speech service is unavailable.")
        return None


# ---------- Text-to-speech ----------
async def _tts_to_file(text, path):
    await edge_tts.Communicate(text, voice=TTS_VOICE).save(path)


def speak(text):
    text = text.strip()
    if not text:
        return
    print(f"Bot: {text}")
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        path = f.name
    try:
        asyncio.run(_tts_to_file(text, path))
        playsound(path)
    finally:
        os.remove(path)


# ---------- LLM (streamed, spoken sentence-by-sentence) ----------
def stream_and_speak(user_input):
    messages.append({"role": "user", "content": user_input})
    buffer, full_reply = "", ""
    for chunk in chat(model=LLM_MODEL, messages=messages, stream=True):
        token = chunk["message"]["content"]
        buffer += token
        full_reply += token
        if re.search(r"[.!?]\s*$", buffer):
            speak(buffer)
            buffer = ""
    speak(buffer)
    messages.append({"role": "assistant", "content": full_reply})


# ---------- Main loop ----------
if __name__ == "__main__":
    speak(f"Hello! Say the wake word whenever you need me.")
    while True:
        wait_for_wake_word()
        speak("Yes?")
        user_input = listen()
        if user_input is None:
            continue
        if user_input.lower().strip() in ("quit", "exit", "goodbye"):
            speak("Goodbye!")
            break
        stream_and_speak(user_input)

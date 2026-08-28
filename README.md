# Free Voice Chatbot

A voice-capable chatbot that costs **$0** to run and needs no API key.

**Live demo:** hosted via GitHub Pages from this repo's root (`index.html`).

## How it works (browser version, this repo's root)

Runs entirely client-side in the visitor's browser — no server, no backend:

| Piece | Tool | Notes |
|---|---|---|
| LLM | [WebLLM](https://github.com/mlc-ai/web-llm) | Runs a small local model (e.g. Llama 3.2 1B) directly in-browser via WebGPU. Downloaded once, cached after that. |
| Speech-to-text | Web Speech API | Built into Chrome/Edge, free, no key. Click the mic button to talk. |
| Text-to-speech | Web Speech API (`speechSynthesis`) | Free, offline, uses your OS/browser voices. Set to prefer a friendly female voice where available. |
| Streaming | WebLLM streaming completions | Starts displaying/speaking a reply sentence-by-sentence rather than waiting for the full response. |

**Requirements**: a WebGPU-capable browser — latest Chrome or Edge on desktop. Safari/Firefox and most mobile browsers don't support WebGPU yet, so the model won't load there.

**No wake word** in this version — porting wake-word detection (openwakeword) to the browser isn't practical, so it's click-to-talk instead.

## Local desktop version

[`local-python-version/`](local-python-version/) contains a separate Python desktop assistant with wake-word support ("Hey Jarvis"), using Ollama for the LLM instead of running in-browser. See its own [README](local-python-version/README.md) for setup. This one needs installing on your machine — it's not part of the hosted website.

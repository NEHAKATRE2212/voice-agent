# AI-Powered Voice Agent
Browser mic -> WAV -> Flask -> STT (Google Web Speech) -> agent (clock, calendar, calculator, LLM) -> TTS (gTTS)

## Run (Python 3.10+)
    pip install -r requirements.txt
    ollama pull llama3.2        # local LLM
    python app.py               # open http://localhost:5000
For a hosted OpenAI-compatible API, set LLM_URL, LLM_API_KEY, LLM_MODEL.
STT and gTTS need internet. You click to start and stop recording (no wake word).

## Test
    pip install pytest && python -m pytest

import base64, io
import speech_recognition as sr
from flask import Flask, jsonify, render_template, request
from gtts import gTTS
from agent import respond

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
history = []  # single local user

def transcribe(file):
    rec = sr.Recognizer()
    with sr.AudioFile(io.BytesIO(file.read())) as source:
        audio = rec.record(source)
    return rec.recognize_google(audio, language="en-IN")

def speak(text):
    try:
        buf = io.BytesIO()
        gTTS(text, lang="en", tld="co.in").write_to_fp(buf)
        return base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return None  # the browser voice is used instead

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/chat")
def chat():
    try:
        if "audio" in request.files:
            text = transcribe(request.files["audio"])
        else:
            text = str((request.get_json(silent=True) or {}).get("text", "")).strip()
    except sr.UnknownValueError:
        return jsonify(error="I couldn't understand that. Please try again."), 422
    except sr.RequestError:
        return jsonify(error="Speech recognition is unreachable. Check your internet."), 503
    except ValueError:
        return jsonify(error="The audio file is not a valid WAV."), 400
    if not text:
        return jsonify(error="Say or type something first."), 400
    reply, tool = respond(text, history)
    history.extend([{"role": "user", "content": text}, {"role": "assistant", "content": reply}])
    del history[:-10]
    return jsonify(heard=text, reply=reply, tool=tool, audio=speak(reply))

if __name__ == "__main__":
    app.run(debug=False, port=5000)

import json

import requests
from flask import Flask, Response, render_template, request, stream_with_context

app = Flask(__name__)

# Configuration for the local LLM (Ollama by default)
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen2.5:latest"  # change to whatever model you've pulled, e.g. "mistral", "phi3"

# In-memory conversation store (single global conversation; fine for local/dev use)
conversation_history = []


@app.route("/")
def index():
    return render_template("index.html", model=MODEL_NAME)


@app.route("/api/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").strip()
    if not user_message:
        return {"error": "Empty message"}, 400

    conversation_history.append({"role": "user", "content": user_message})

    def generate():
        assistant_reply = ""
        payload = {
            "model": MODEL_NAME,
            "messages": conversation_history,
            "stream": True,
        }

        try:
            with requests.post(OLLAMA_URL, json=payload, stream=True, timeout=120) as r:
                r.raise_for_status()
                for line in r.iter_lines():
                    if not line:
                        continue
                    chunk = json.loads(line.decode("utf-8"))
                    content = chunk.get("message", {}).get("content", "")
                    if content:
                        assistant_reply += content
                        yield f"data: {json.dumps({'content': content})}\n\n"
                    if chunk.get("done"):
                        break
        except requests.exceptions.ConnectionError:
            err = (
                "Could not reach the local LLM at "
                f"{OLLAMA_URL}. Is Ollama running? Try: `ollama serve`"
            )
            yield f"data: {json.dumps({'error': err})}\n\n"
            return
        except requests.exceptions.RequestException as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
            return

        conversation_history.append({"role": "assistant", "content": assistant_reply})
        yield "data: [DONE]\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")


@app.route("/api/reset", methods=["POST"])
def reset():
    conversation_history.clear()
    return {"status": "cleared"}


if __name__ == "__main__":
    app.run(debug=True, port=5000)

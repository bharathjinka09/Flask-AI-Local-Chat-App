# Flask Local LLM Chat

A minimal Flask chat app that streams responses from a locally running LLM via [Ollama](https://ollama.com).

## UI

- Responsive chat layout for desktop and mobile screens.
- Mobile-friendly input area with touch-sized controls.
- Full-height mobile view using dynamic viewport sizing.

Frontend files:

- `templates/index.html` contains the chat page markup.
- `static/style.css` contains responsive styling and layout rules.
- `static/chat.js` handles message send/stream/reset behavior.

## Step-by-step setup (new users)

Follow these steps in order after cloning the repository.

1. Clone the repository and open the folder.

   ```bash
   git clone <your-repo-url>
   cd flask-local-AI-chat-app
   ```

2. Verify Python is installed (3.9+ recommended).

   ```bash
   python --version
   ```

   If this command fails, install Python from https://www.python.org/downloads/ and run the command again.

3. Create and activate a virtual environment (recommended).

   Windows PowerShell:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   macOS/Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install Python dependencies.

   ```bash
   pip install -r requirements.txt
   ```

5. Install Ollama and start the local model server.

   - Download Ollama: https://ollama.com/download
   - Start Ollama server (if not already running):

   ```bash
   ollama serve
   ```

6. Pull a model (first time only).

   ```bash
   ollama pull qwen2.5
   ```

7. Confirm the app model name in app.py.

   The default is:

   ```python
   MODEL_NAME = "qwen2.5:latest"
   ```

   If you pulled a different tag, update this value to match it exactly.
   You can confirm installed model tags with:

   ```bash
   ollama list
   ```

8. Run the Flask app.

   ```bash
   python app.py
   ```

9. Open the app in your browser.

   Go to http://localhost:5000

10. Test a message.

   Type a prompt and click Send. You should see streaming output from the local model.

## Quick troubleshooting

- Error about connecting to Ollama:
  - Make sure ollama serve is running in another terminal.
  - Check that app.py points to http://localhost:11434.
- Model not found:
  - Run ollama pull <model-name> and ensure MODEL_NAME in app.py matches.
- Python package install issues:
  - Upgrade pip first: python -m pip install --upgrade pip
  - Re-run pip install -r requirements.txt

## How it works

- `app.py` exposes `POST /api/chat`, which forwards your message + conversation history to Ollama's `/api/chat` endpoint at `http://localhost:11434` and streams the response back to the browser using Server-Sent Events (SSE).
- Conversation history is kept in memory server-side (resets on restart, or via the Reset button).
- `POST /api/reset` clears the conversation.

## Using a different local LLM server

If you're using **LM Studio**, **text-generation-webui**, or **llama.cpp's server**, most expose an OpenAI-compatible endpoint (e.g. `http://localhost:1234/v1/chat/completions` or `http://localhost:8080/v1/chat/completions`). To adapt:

1. Change `OLLAMA_URL` in `app.py` to that endpoint.
2. Change the payload format to OpenAI's chat completions schema (`{"model": ..., "messages": ..., "stream": True}` — same shape, Ollama already mimics it closely).
3. Adjust the streaming parse logic in `generate()` to match that server's SSE chunk format (OpenAI-compatible servers send `data: {...}` lines with `choices[0].delta.content` instead of `message.content`).

## Notes

- This is a dev setup (`debug=True`, in-memory history, single global conversation). For multi-user or production use, add per-session history (e.g. Flask sessions or a database) and run behind a proper WSGI server (gunicorn/waitress).

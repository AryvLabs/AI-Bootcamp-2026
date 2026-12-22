import os
from flask import Flask, render_template, request, jsonify, session
from provider import get_chat_response

app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")

# In-memory store: maps session ID → conversation history list.
# History format mirrors what the Gemini SDK expects:
#   [{"role": "user"|"model", "parts": ["text"]}, ...]
chat_histories: dict = {}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    if "id" not in session:
        session["id"] = os.urandom(16).hex()

    session_id = session["id"]
    history = chat_histories.get(session_id, [])

    reply, updated_history, tool_log = get_chat_response(history, user_message)
    chat_histories[session_id] = updated_history

    # tool_log is a list of {"tool": str, "args": dict, "result": str}.
    # The UI uses it to show which tools were called this turn.
    return jsonify({"reply": reply, "tool_log": tool_log})


if __name__ == "__main__":
    app.run(debug=True)

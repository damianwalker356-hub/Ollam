from flask import Flask, request, jsonify, send_from_directory
from agent import ChatAgent

app = Flask(__name__, static_folder=".", static_url_path="")
sessions = {}   # one agent per browser session

@app.get("/")
def home():
    return send_from_directory(".", "index.html")

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    text, sid = data.get("q", "").strip(), data.get("sid", "default")
    if not text:
        return jsonify(error="empty message"), 400
    agent = sessions.setdefault(sid, ChatAgent())
    try:
        return jsonify(answer=agent.reply(text))
    except Exception as e:
        return jsonify(error=str(e)), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)

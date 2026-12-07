import os
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
SYSTEM_PROMPT = (
    "You are Lakshya AI, a helpful, honest and friendly assistant. "
    "Reply in the language used by the user, including Hindi or Hinglish. "
    "Explain clearly and do not pretend to have abilities or information you do not have."
)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/health")
def health():
    return jsonify({"ok": True, "ai_configured": bool(GEMINI_API_KEY)})

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "Message khaali hai."}), 400
    if len(message) > 4000:
        return jsonify({"error": "Message bahut lamba hai. 4000 characters tak bhejo."}), 400
    if not GEMINI_API_KEY:
        return jsonify({
            "reply": "LAKSHYA AI ka interface ready hai! AI engine connect karne ke liye server par GEMINI_API_KEY set karni hogi. API key kabhi chat ya frontend mein share mat karna."
        })

    contents = []
    for item in history[-12:]:
        role = item.get("role")
        text = str(item.get("text", "")).strip()
        if role in ("user", "model") and text:
            contents.append({"role": role, "parts": [{"text": text[:4000]}]})
    contents.append({"role": "user", "parts": [{"text": message}]})

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 1200}
    }

    try:
        response = requests.post(url, json=payload, timeout=60)
        if response.status_code != 200:
            return jsonify({"error": "AI provider ne request accept nahi ki. Model/key settings check karo."}), 502
        result = response.json()
        reply = result["candidates"][0]["content"]["parts"][0]["text"]
        return jsonify({"reply": reply})
    except requests.Timeout:
        return jsonify({"error": "AI response mein timeout ho gaya. Thodi der baad try karo."}), 504
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError):
        return jsonify({"error": "AI se response nahi mila. Server logs check karo."}), 502

if __name__ == "__main__":
    # Local development only. Do not expose Flask's debug server publicly.
    app.run(host="127.0.0.1", port=5000, debug=True)

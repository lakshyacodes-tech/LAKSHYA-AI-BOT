import os, base64, requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 7 * 1024 * 1024

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/health")
def health():
    return jsonify({"ok": True, "configured": bool(API_KEY), "model": MODEL})

@app.post("/api/chat")
def chat():
    if not API_KEY:
        return jsonify({"error": "Server par GEMINI_API_KEY set nahi hai. Render Environment mein API key add karo."}), 503
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    history = data.get("history") or []
    image_data = data.get("image")
    if not message and not image_data:
        return jsonify({"error": "Pehle message likho ya image attach karo."}), 400

    contents = []
    for item in history[-12:]:
        role = "model" if item.get("role") == "assistant" else "user"
        txt = str(item.get("text", ""))[:5000]
        if txt:
            contents.append({"role": role, "parts": [{"text": txt}]})

    parts = []
    if message:
        parts.append({"text": message})
    if image_data:
        try:
            mime = image_data.get("mimeType", "")
            raw = image_data.get("data", "")
            if mime not in ("image/jpeg", "image/png", "image/webp"):
                return jsonify({"error": "Sirf JPG, PNG aur WEBP images supported hain."}), 400
            decoded = base64.b64decode(raw, validate=True)
            if len(decoded) > 5 * 1024 * 1024:
                return jsonify({"error": "Image 5 MB se chhoti honi chahiye."}), 413
            parts.append({"inline_data": {"mime_type": mime, "data": base64.b64encode(decoded).decode("ascii")}})
        except Exception:
            return jsonify({"error": "Image read nahi ho paayi. Dobara attach karo."}), 400
    contents.append({"role": "user", "parts": parts})

    try:
        response = requests.post(API_URL, headers={"x-goog-api-key": API_KEY},
            json={"contents": contents, "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048}},
            timeout=90)
        try:
            payload = response.json()
        except ValueError:
            payload = {}
        if response.status_code != 200:
            detail = payload.get("error", {}).get("message", f"Provider error {response.status_code}")
            return jsonify({"error": f"Gemini error: {detail}"}), 502
        answer = "".join(p.get("text", "") for p in payload.get("candidates", [{}])[0].get("content", {}).get("parts", []))
        if not answer:
            return jsonify({"error": "AI se empty response mila. Dobara try karo."}), 502
        return jsonify({"reply": answer})
    except requests.Timeout:
        return jsonify({"error": "Request timeout ho gayi. Thodi der baad try karo."}), 504
    except requests.RequestException as exc:
        return jsonify({"error": f"Network error: {str(exc)[:180]}"}), 502

@app.errorhandler(413)
def too_large(_):
    return jsonify({"error": "Upload size limit 7 MB hai."}), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))

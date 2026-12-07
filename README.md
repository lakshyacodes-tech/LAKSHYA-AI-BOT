# LAKSHYA AI — starter project

A responsive web chat starter with a Flask backend and a Gemini API adapter.

## 1. Run locally (Termux, Linux, macOS, Windows)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Open `http://127.0.0.1:5000`.

On Windows activate with `.venv\\Scripts\\activate`.

## 2. Connect an AI model

A parent/guardian should review the provider's age requirements and terms and help manage any API account/key.

1. Create an API key using the provider's official developer console, if eligible.
2. Put the key only in the server-side `.env` file:
   `GEMINI_API_KEY=your_key_here`
3. Set `GEMINI_MODEL` to a model currently enabled for that key.
4. Restart the Flask process.

Never put an API key in `static/`, HTML, JavaScript, screenshots, or a public Git repository. Never send it in this chat.

The free tier has usage limits and provider data-handling terms. Check the current official pricing and privacy terms before sending personal or sensitive information.

## 3. Important deployment note

This is a development starter, not yet a public production service. It has no user login, per-user database, abuse protection, or HTTPS setup. Do not expose it publicly as-is. Add authentication, rate limiting, secure HTTPS, and persistent per-user chat storage before public launch.

## Current features

- Responsive chat UI for phone and desktop
- Flask chat endpoint
- Conversation context kept in the browser tab
- Server-side API key handling
- Friendly no-key demo response

# LAKSHYA AI Premium

Premium responsive AI chat web app using Flask + Gemini API.

## Deploy on Render
- Build: `pip install -r requirements.txt`
- Start: `gunicorn app:app --workers 1 --threads 4 --timeout 120`
- Add `GEMINI_API_KEY` in Render Environment. Never commit your API key.

## Branding
- Owner: LAKSHYA
- Telegram: https://t.me/lakshyaxgod1
- Instagram: https://instagram.com/lakshyaacoree

## Notes
Chat history is stored locally in the browser (localStorage), not synced across devices. The included manifest and service worker make this installable as a PWA on supported browsers. A native Android APK can be built later with Capacitor or Trusted Web Activity.

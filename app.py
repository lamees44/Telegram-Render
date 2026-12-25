"""Flask application for local ngrok testing and Render deployment."""
import hmac
import os
import re

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
import requests

from bot import reply
from data import PRODUCTS

load_dotenv()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        TELEGRAM_BOT_TOKEN=os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(),
        TELEGRAM_BOT_USERNAME=os.environ.get("TELEGRAM_BOT_USERNAME", "").strip().lstrip("@"),
        WEBHOOK_SECRET=os.environ.get("WEBHOOK_SECRET", "").strip(),
        MAX_CONTENT_LENGTH=64 * 1024,
        COMPLAINT_DB=os.environ.get("COMPLAINT_DB"),
    )
    if test_config:
        app.config.update(test_config)

    @app.get("/")
    def index():
        username = app.config["TELEGRAM_BOT_USERNAME"]
        telegram_url = f"https://t.me/{username}" if re.fullmatch(r"[A-Za-z0-9_]{5,32}", username) else None
        return render_template("index.html", products=PRODUCTS, telegram_url=telegram_url,
                               telegram_username=username if telegram_url else None)

    @app.get("/health")
    def health():
        return jsonify(status="ok", project="Telegram-Render")

    @app.post("/api/chat")
    def web_chat():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not isinstance(data.get("message"), str):
            return jsonify(error="Invalid message"), 400
        message = data["message"].strip()
        if not message or len(message) > 800:
            return jsonify(error="Message must contain 1–800 characters"), 400
        return jsonify(reply=reply(message, source="web", db_path=app.config["COMPLAINT_DB"]))

    @app.post("/webhook")
    def webhook():
        token = app.config["TELEGRAM_BOT_TOKEN"]
        secret = app.config["WEBHOOK_SECRET"]
        if not token or not secret:
            return jsonify(error="Telegram is not configured"), 503
        incoming = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if not hmac.compare_digest(incoming.encode(), secret.encode()):
            return jsonify(error="Forbidden"), 403
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Invalid update"), 400
        message = data.get("message")
        if not isinstance(message, dict):
            return jsonify(ok=True)
        chat = message.get("chat", {})
        if not isinstance(chat, dict) or chat.get("type") != "private" or not isinstance(chat.get("id"), int):
            return jsonify(ok=True)
        message_text = message.get("text")
        if not isinstance(message_text, str) or not message_text.strip():
            answer = "الرجاء إرسال رسالة نصية. Please send a text message."
        else:
            answer = reply(message_text[:800], source="telegram",
                           event_id=data.get("update_id"), db_path=app.config["COMPLAINT_DB"])
        payload = {
            "chat_id": chat["id"],
            "text": answer,
            "reply_markup": {
                "keyboard": [[{"text": "حالة الطلب"}, {"text": "أوقات الدوام"}],
                             [{"text": "شكوى"}, {"text": "المنتجات والأسعار"}]],
                "resize_keyboard": True,
            },
        }
        try:
            response = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json=payload, timeout=8)
            if not response.ok or not response.json().get("ok"):
                app.logger.warning("Telegram rejected sendMessage.")
                return jsonify(error="Telegram send failed"), 502
        except (requests.RequestException, ValueError):
            # Never log the error URL; it could contain the API token.
            app.logger.warning("Telegram API unavailable.")
            return jsonify(error="Telegram send failed"), 502
        return jsonify(ok=True)

    return app


app = create_app()

if __name__ == "__main__":
    # Local development server only. Render uses Gunicorn.
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)

"""Register or inspect the Telegram webhook without putting secrets in URLs in a browser."""
import argparse
import json
import os
import re
import sys
from urllib.parse import urlsplit

import requests
from dotenv import load_dotenv

load_dotenv()


def api(method, payload=None):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in your .env file first.")
    try:
        response = requests.post(f"https://api.telegram.org/bot{token}/{method}", json=payload or {}, timeout=20)
        result = response.json()
    except (requests.RequestException, ValueError):
        raise RuntimeError("Could not reach Telegram API. Check your connection.") from None
    if not response.ok or not result.get("ok"):
        raise RuntimeError(f"Telegram rejected {method}: {result.get('description', 'Unknown error')}")
    return result["result"]


def main():
    parser = argparse.ArgumentParser(description="Telegram-Render webhook setup")
    parser.add_argument("command", choices=["set", "info", "delete", "bot"])
    parser.add_argument("url", nargs="?", help="Public HTTPS base URL, from ngrok or Render")
    args = parser.parse_args()
    try:
        if args.command == "set":
            if not args.url:
                raise RuntimeError("Provide your public HTTPS URL.")
            parts = urlsplit(args.url)
            if parts.scheme != "https" or not parts.hostname or parts.username or parts.password or parts.query or parts.fragment or parts.path not in ("", "/", "/webhook", "/webhook/"):
                raise RuntimeError("Use an HTTPS base URL (for example https://your-app.onrender.com).")
            secret = os.environ.get("WEBHOOK_SECRET", "").strip()
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", secret):
                raise RuntimeError("Set WEBHOOK_SECRET to 1–256 letters, digits, _ or - in .env.")
            url = f"https://{parts.netloc}/webhook"
            result = api("setWebhook", {
                "url": url, "secret_token": secret, "allowed_updates": ["message"],
            })
            print(f"Webhook registered: {url} ({result})")
        elif args.command == "info":
            result = api("getWebhookInfo")
            print(json.dumps({key: result.get(key) for key in ("url", "pending_update_count", "last_error_message")
                              if key in result}, indent=2, ensure_ascii=False))
        elif args.command == "bot":
            result = api("getMe")
            print(f"Your bot: https://t.me/{result.get('username')}")
        else:
            print(f"Webhook deleted: {api('deleteWebhook')}")
    except RuntimeError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

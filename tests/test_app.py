import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from app import create_app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.sqlite3"
        self.app = create_app({
            "TESTING": True,
            "TELEGRAM_BOT_TOKEN": "fake-token-for-test",
            "WEBHOOK_SECRET": "test-secret",
            "TELEGRAM_BOT_USERNAME": "example_demo_bot",
            "COMPLAINT_DB": str(self.db),
        })
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def chat(self, message):
        result = self.client.post("/api/chat", json={"message": message})
        self.assertEqual(result.status_code, 200)
        return result.json["reply"]

    def test_store(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("البهاء للإلكترونيات".encode(), response.data)
        self.assertIn(b"https://t.me/example_demo_bot", response.data)
        with self.client.get("/static/chat.js") as asset:
            self.assertEqual(asset.status_code, 200)
        self.assertEqual(self.client.get("/health").json["status"], "ok")

    def test_orders(self):
        self.assertIn("قيد التجهيز", self.chat("حالة الطلب ١٠٠١"))
        self.assertIn("Shipped", self.chat("Order 1002"))
        self.assertIn("Delivered", self.chat("Order 1003"))
        self.assertIn("not found", self.chat("Order 9999"))
        self.assertIn("4 أرقام", self.chat("حالة الطلب"))

    def test_business_hours_and_catalog(self):
        self.assertIn("الجمعة", self.chat("أوقات الدوام"))
        self.assertIn("9 AM", self.chat("business hours"))
        self.assertIn("149", self.chat("كم سعر سماعات لاسلكية؟"))
        self.assertIn("Power bank", self.chat("products"))

    def test_complaint(self):
        self.assertIn("اكتب", self.chat("شكوى"))
        self.assertFalse(self.db.exists())
        answer = self.chat("شكوى: الشاحن الذي وصلني تالف")
        self.assertIn("BH-", answer)
        with sqlite3.connect(self.db) as db:
            row = db.execute("SELECT message, source FROM complaints").fetchone()
        self.assertEqual(row, ("الشاحن الذي وصلني تالف", "web"))

    def test_bad_requests(self):
        self.assertEqual(self.client.post("/api/chat", json={"message": ""}).status_code, 400)
        self.assertEqual(self.client.post("/api/chat", json={"message": 123}).status_code, 400)
        self.assertEqual(self.client.post("/api/chat", json={"message": "x" * 801}).status_code, 400)
        self.assertEqual(self.client.post("/webhook", json={}).status_code, 403)

    @patch("app.requests.post")
    def test_telegram_webhook(self, send):
        send.return_value = Mock(ok=True, json=lambda: {"ok": True})
        update = {"update_id": 1, "message": {"chat": {"id": 123, "type": "private"}, "text": "Order 1002"}}
        response = self.client.post("/webhook", json=update,
            headers={"X-Telegram-Bot-Api-Secret-Token": "test-secret"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("Shipped", send.call_args.kwargs["json"]["text"])
        self.assertEqual(send.call_args.kwargs["json"]["chat_id"], 123)
        self.assertTrue(send.call_args.args[0].endswith("/sendMessage"))

    @patch("app.requests.post")
    def test_telegram_complaint_retry(self, send):
        send.return_value = Mock(ok=True, json=lambda: {"ok": True})
        update = {"update_id": 44, "message": {"chat": {"id": 123, "type": "private"},
                                              "text": "Complaint: My order arrived damaged"}}
        for _ in range(2):
            self.client.post("/webhook", json=update, headers={"X-Telegram-Bot-Api-Secret-Token": "test-secret"})
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM complaints").fetchone()[0], 1)

    @patch("app.requests.post")
    def test_telegram_ignores_group(self, send):
        update = {"message": {"chat": {"id": 3, "type": "group"}, "text": "Hi"}}
        response = self.client.post("/webhook", json=update,
            headers={"X-Telegram-Bot-Api-Secret-Token": "test-secret"})
        self.assertEqual(response.status_code, 200)
        send.assert_not_called()


if __name__ == "__main__":
    unittest.main()

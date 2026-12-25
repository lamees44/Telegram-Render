"""Shared customer-service logic for the browser chat and Telegram webhook."""
import hashlib
import os
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from data import ORDERS, PRODUCTS

DEFAULT_DB = Path(__file__).resolve().parent / "complaints.sqlite3"


def normalize(text):
    text = text.strip().lower().translate(str.maketrans(
        "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹أإآى", "01234567890123456789اااي"))
    return re.sub(r"[\u064b-\u065f\u0670]", "", text)


def arabic(text):
    return bool(re.search(r"[\u0600-\u06ff]", text))


def store_complaint(message, source, event_id=None, db_path=None):
    """Save demo complaints. Telegram update IDs prevent duplicate tickets."""
    path = str(db_path or os.environ.get("COMPLAINT_DB") or DEFAULT_DB)
    key = (hashlib.sha256(f"{source}:{event_id}".encode()).hexdigest()[:12]
           if event_id is not None else uuid.uuid4().hex[:12])
    ticket = "BH-" + key.upper()
    with sqlite3.connect(path, timeout=8) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                ticket TEXT PRIMARY KEY, message TEXT NOT NULL,
                source TEXT NOT NULL, created_at TEXT NOT NULL
            )
        """)
        connection.execute(
            "INSERT OR IGNORE INTO complaints VALUES (?, ?, ?, ?)",
            (ticket, message[:800], source, datetime.now(timezone.utc).isoformat()),
        )
    return ticket


def reply(text, source="web", event_id=None, db_path=None):
    text = text.strip()
    clean = normalize(text)
    ar = arabic(text)
    if clean.startswith("/start") or clean.startswith("/help"):
        return ("أهلاً بك في البهاء للإلكترونيات! 👋\n"
                "أنا مساعد خدمة العملاء. اختر أو اكتب:\n"
                "• حالة الطلب (مثل: طلب 1001)\n"
                "• أوقات الدوام\n• شكوى: اكتب المشكلة\n• المنتجات والأسعار\n"
                "Welcome! You can also ask in English.")
    if not clean:
        return "اكتب سؤالك من فضلك. / Please type your question."

    # Complaints come first, so order numbers in complaint text are not
    # accidentally treated as order-status requests.
    complaint_match = re.match(
        r"^(?:/complaint(?:@[a-z0-9_]+)?|complaint|شكوى|شكوي|شكوتي)\s*[:：-]?\s*",
        clean,
    )
    if complaint_match:
        # Slice the original text using the original prefix match so Arabic
        # diacritics removed during normalization do not change the content.
        raw_match = re.match(
            r"^(?:/complaint(?:@[a-z0-9_]+)?|complaint|شكوى|شكوي|شكوتي)\s*[:：-]?\s*",
            text, flags=re.I)
        detail = text[raw_match.end():].strip() if raw_match else ""
        # Menu labels are prompts, not actual complaints.
        if len(detail) < 5 or normalize(detail) in ("جديده", "جديدة", "تقديم", "new"):
            return ("لتقديم شكوى، اكتب: شكوى: ثم وصف المشكلة (دون بيانات شخصية)."
                    if ar else "To submit a complaint, type: Complaint: followed by the issue (no personal details).")
        ticket = store_complaint(detail, source, event_id, db_path)
        return (f"تم تسجيل شكواك في النظام التجريبي. رقم المتابعة: {ticket}. شكراً لتواصلك معنا."
                if ar else f"Your complaint has been recorded in the demo system. Ticket: {ticket}. Thank you.")
    if any(word in clean for word in ("شكوي", "شكوى", "complain", "مشكله", "مشكلة", "تالف", "معطل")):
        return ("لتقديم شكوى اكتب: شكوى: ثم وصف المشكلة." if ar
                else "Please type Complaint: followed by the issue.")

    # Order status: all records are fictional and expose no customer data.
    order = re.search(r"(?<!\d)(\d{4})(?!\d)", clean)
    order_intent = any(word in clean for word in ("طلب", "order", "tracking", "تتبع", "شحن"))
    if order or order_intent:
        if not order:
            return ("أرسل رقم طلبك المكون من 4 أرقام، مثال: طلب 1001."
                    if ar else "Send your four-digit order number, e.g. Order 1001.")
        order_id = order.group(1)
        status = ORDERS.get(order_id)
        if not status:
            return (f"الطلب #{order_id} غير موجود في بياناتنا التجريبية. تأكد من الرقم."
                    if ar else f"Order #{order_id} was not found in our demo data.")
        return (f"حالة الطلب #{order_id}: {status[0]}." if ar else
                f"Order #{order_id}: {status[1]}.")

    if any(word in clean for word in ("دوام", "ساعات", "مواعيد", "تفتح", "تغلق", "متي", "hours", "opening", "closing", "open", "close")):
        return ("أوقات الدوام التجريبية: السبت–الخميس، 9 صباحاً–6 مساءً. الجمعة مغلق."
                if ar else "Demo business hours: Saturday–Thursday, 9 AM–6 PM. Closed on Friday.")
    for product in PRODUCTS:
        if any(normalize(word) in clean for word in product["keywords"]):
            return (f"{product['name']} — السعر التجريبي {product['price']} شيكل. {product['detail']}."
                    if ar else f"{product['en']} — demo price: ₪{product['price']}.")
    if any(word in clean for word in ("منتج", "منتجات", "اسعار", "السعر", "product", "catalog", "price", "electronics")):
        return ("المنتجات المتاحة (أسعار تجريبية):\n" + "\n".join(f"• {p['name']}: {p['price']} شيكل" for p in PRODUCTS)
                if ar else "Demo catalog:\n" + "\n".join(f"• {p['en']}: ₪{p['price']}" for p in PRODUCTS))
    if any(word in clean for word in ("شكرا", "يسلمو", "thank")):
        return "على الرحب والسعة! 😊" if ar else "You're welcome! 😊"
    if clean in ("hi", "hello", "hey", "مرحبا", "اهلا", "السلام عليكم", "هاي"):
        return ("أهلاً بك في البهاء للإلكترونيات! كيف يمكنني مساعدتك؟"
                if ar else "Welcome to Al Bahaa Electronics! How can I help you?")
    return ("أستطيع مساعدتك في حالة الطلب، أوقات الدوام، الشكاوى، والمنتجات. اختر أحدها من فضلك."
            if ar else "I can help with order status, business hours, complaints, and products. Please choose one.")

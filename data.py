"""Demonstration catalog and example orders for Assignment #13."""

PRODUCTS = [
    {"id": "headphones", "name": "سماعات لاسلكية", "en": "Wireless headphones", "price": 149,
     "detail": "اتصال Bluetooth • بطارية قابلة للشحن", "icon": "🎧", "color": "violet",
     "keywords": ["headphone", "headset", "سماعة", "سماعات"]},
    {"id": "charger", "name": "شاحن سريع", "en": "Fast charger", "price": 59,
     "detail": "USB-C • قدرة 30W", "icon": "⚡", "color": "amber",
     "keywords": ["charger", "شاحن", "شواحن"]},
    {"id": "powerbank", "name": "باور بانك", "en": "Power bank", "price": 89,
     "detail": "سعة 10,000mAh • شحن محمول", "icon": "🔋", "color": "green",
     "keywords": ["power bank", "powerbank", "باور بانك", "بطارية متنقلة"]},
    {"id": "keyboard", "name": "لوحة مفاتيح", "en": "Keyboard", "price": 109,
     "detail": "تصميم مريح • USB", "icon": "⌨", "color": "blue",
     "keywords": ["keyboard", "لوحة مفاتيح", "كيبورد"]},
]

ORDERS = {
    "1001": ("قيد التجهيز", "Preparing"),
    "1002": ("تم الشحن", "Shipped"),
    "1003": ("تم التسليم", "Delivered"),
    "1004": ("ملغى", "Cancelled"),
}

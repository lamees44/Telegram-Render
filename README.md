# Telegram-Render | Al Bahaa Electronics
## Assignment #13 — البهاء للإلكترونيات

مشروع متجر إلكترونيات **تعليمي تجريبي** مع مساعد خدمة عملاء باللغة العربية والإنجليزية، يعمل من الموقع ومن Telegram. يعتمد على Flask وTelegram Bot API وWebhook، ويمكن تشغيله محلياً باستخدام ngrok أو نشره على Render من مستودع GitHub.

## 1. إمكانيات المشروع

- واجهة متجر متجاوبة، مع كتالوج تجريبي وأزرار خدمة العملاء.
- بوت مشترك بين الموقع وتليجرام: حالة الطلب، أوقات العمل، المنتجات، والشكاوى.
- حفظ الشكاوى في SQLite مع رقم متابعة (لا يتم إرسالها لموظف حقيقي).
- Webhook يستقبل طلبات POST من Telegram ويتأكد من ترويسة السر قبل الرد.
- إعدادات Render جاهزة، واستخدام متغيرات البيئة لحفظ الأسرار.
- اختبارات آلية للسلوك الأساسي وخط Webhook باستخدام محاكاة Telegram.

### كيف يعمل؟
```
Web browser  --> POST /api/chat --> Flask --> bot.py --> reply
Telegram     --> HTTPS POST /webhook --> Flask --> bot.py
                                      --> Telegram sendMessage --> Customer

Local:  Telegram --> ngrok URL --> localhost:5000
Cloud:  Telegram --> Render HTTPS URL --> Flask / Gunicorn
GitHub: Source code --> Render builds and deploys
```

**مهم:** الواجهة تعمل محلياً من دون حساب تليجرام. عند تفعيل Telegram عليك إنشاء بوت خاص بك وتسجيل الـWebhook. بوت Telegram واحد يستقبل تحديثاته في عنوان Webhook واحد فقط؛ التسجيل على Render يستبدل عنوان ngrok، والعكس.

## 2. تشغيل المشروع محلياً — Windows

1. فك ضغط ملف المشروع.
2. افتح المجلد `Telegram-Render` في VS Code.
3. تأكد من تثبيت Python 3.11 أو 3.12 من [python.org](https://www.python.org/downloads/).
4. افتح CMD داخل المجلد (Terminal → New Terminal، ثم اختر Command Prompt إذا لزم).

اكتب الأوامر التالية بالترتيب:

```cmd
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
.venv\Scripts\python.exe app.py
```

بدلاً من هذه الأوامر، يمكنك تشغيل `start_local.bat` بالنقر عليه مرتين. لا تغلق نافذة السيرفر أثناء الاستخدام.

افتح [http://127.0.0.1:5000](http://127.0.0.1:5000).

> على macOS أو Linux استخدم `python3 -m venv .venv` ثم `.venv/bin/python -m pip install -r requirements.txt` و`cp .env.example .env` ثم `.venv/bin/python app.py`.

## 3. إنشاء البوت الحقيقي في Telegram

1. افتح Telegram وابحث عن الحساب الرسمي [@BotFather](https://t.me/BotFather).
2. أرسل `/newbot`.
3. اسم البوت المقترح: **Al Bahaa Electronics**.
4. اختر username فريداً ينتهي بـ `bot` (مثلاً `AlBahaaElectronics2026_bot` إن كان متاحاً).
5. ستحصل على Bot Token. **لا ترسله في المحادثات أو ترفعه إلى GitHub.**
6. أوقف السيرفر بـ Ctrl+C، ثم افتح ملف `.env` في VS Code.
7. أنشئ سراً عشوائياً عبر CMD:

```cmd
.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
```

ضع القيم الخاصة بك في الملف، بدون أقواس أو @ أو اقتباسات:

```dotenv
TELEGRAM_BOT_TOKEN=YOUR_REAL_BOT_TOKEN
TELEGRAM_BOT_USERNAME=YOUR_ACTUAL_BOT_USERNAME
WEBHOOK_SECRET=YOUR_GENERATED_RANDOM_SECRET
PORT=5000
```

احفظ الملف. للتحقق من اسم البوت والتوكن:

```cmd
.venv\Scripts\python.exe webhook.py bot
```

أعد تشغيل السيرفر:

```cmd
.venv\Scripts\python.exe app.py
```

## 4. ربط البوت بجهازك — ngrok

1. أنشئ حساباً في [ngrok](https://dashboard.ngrok.com/) وثبّت أداة ngrok حسب تعليمات موقعه.
2. في نافذة CMD ثانية (والسيرفر ما زال يعمل)، انسخ أمر التوثيق الخاص بحسابك من ngrok dashboard، مثل:

```cmd
ngrok config add-authtoken YOUR_NGROK_AUTHTOKEN
ngrok http 5000
```

3. سيظهر عنوان HTTPS عام تحت Forwarding؛ انسخه. مثال توضيحي لاستخدامه:

```text
https://example.ngrok-free.app
```

4. افتح CMD ثالثة داخل مجلد المشروع، ثم سجّل العنوان الحقيقي:

```cmd
.venv\Scripts\python.exe webhook.py set https://YOUR-NGROK-URL
.venv\Scripts\python.exe webhook.py info
```

5. افتح البوت في Telegram من رابط اسم المستخدم الحقيقي، واضغط Start وأرسل `طلب 1001` أو `أوقات الدوام`. يمكنك أيضاً فتح الرابط العام في المتصفح لرؤية واجهة المتجر.
6. إذا تغير رابط ngrok، أعد تنفيذ أمر `webhook.py set` بالرابط الجديد. يجب إبقاء جهازك والسيرفر وngrok قيد التشغيل كي يصل Telegram إلى المشروع المحلي.

## 5. رفع المشروع على GitHub

ثبّت [Git for Windows](https://git-scm.com/download/win) إن لم يكن مثبتاً. تأكد من أن ملف `.gitignore` موجود، وأن `.env` يحتوي على بياناتك الخاصة وليس ضمن الملفات التي سترفعها.

افتح CMD داخل المجلد الذي يحتوي على `app.py`:

```cmd
git init
git add .
git status
git commit -m "Build Telegram-Render customer service chatbot"
git branch -M main
```

إذا طلب Git اسمك وبريدك، أدخل هويتك الحقيقية التي تريد إظهارها في سجل commits:

```cmd
git config user.name "YOUR NAME"
git config user.email "YOUR GITHUB EMAIL"
git commit -m "Build Telegram-Render customer service chatbot"
```

1. ادخل إلى [GitHub](https://github.com/new) وأنشئ مستودعاً باسم `Telegram-Render` (خاص أو عام حسب متطلبات الدكتور).
2. اترك README و.gitignore وLicense غير محددة عند الإنشاء لتفادي تضارب الملفات.
3. انسخ رابط مستودعك الحقيقي HTTPS، ثم نفّذ:

```cmd
git remote add origin https://github.com/YOUR_USERNAME/Telegram-Render.git
git push -u origin main
```

سجّل الدخول إذا طلب Git ذلك. افحص GitHub للتأكد من وجود `app.py` و`requirements.txt` وملفات الواجهة، ومن **عدم وجود .env**.

## 6. النشر على Render

1. ادخل إلى [Render Dashboard](https://dashboard.render.com/) وسجّل الدخول.
2. اختر **New → Web Service** ثم اربط حساب GitHub والمستودع `Telegram-Render`.
3. اختر الإعدادات:
   - Name: `telegram-render-albahaa` (أو اسم متاح)
   - Language/Runtime: Python
   - Branch: main
   - Root Directory: اتركه فارغاً إذا كانت الملفات في جذر المستودع
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn --bind 0.0.0.0:$PORT app:app`
   - Instance Type: Free عند توفرها (أو خيارك المناسب)
   - Health Check Path (إن ظهر): `/health`
4. في **Environment Variables** أضف:
   - `TELEGRAM_BOT_TOKEN`: التوكن الحقيقي من BotFather
   - `TELEGRAM_BOT_USERNAME`: اسم المستخدم دون @
   - `WEBHOOK_SECRET`: نفس السر الموجود في .env المحلي
5. اختر **Deploy Web Service** وانتظر حتى تصبح الخدمة Live. افتح رابط `onrender.com` الحقيقي الذي يظهر في لوحة Render.
6. من CMD على جهازك، سجل رابط Render الحقيقي (هذا ينقل البوت من ngrok إلى Render):

```cmd
.venv\Scripts\python.exe webhook.py set https://YOUR-SERVICE.onrender.com
.venv\Scripts\python.exe webhook.py info
```

تأكد من أن url في getWebhookInfo ينتهي بـ `/webhook` ويشير إلى Render، ثم أرسل رسالة للبوت الحقيقي من Telegram. افتح صفحة المتجر على Render للتأكد من عملها. بعد ذلك يمكنك إيقاف ngrok والسيرفر المحلي؛ الخدمة المنشورة لا تعتمد على جهازك.

> بديل: يحتوي المشروع على `render.yaml` لاستخدام Render Blueprint. لا تنشر Blueprint وWeb Service منفصلين لنفس البوت دون حاجة.
> الخدمة المجانية قد تتوقف مؤقتاً عندما تكون غير نشطة، وقد يطول الرد الأول. قرصها المحلي مؤقت: سجل الشكاوى التجريبي في SQLite قد يُفقد عند إعادة التشغيل أو النشر؛ لبيئة إنتاج حقيقية استخدم قاعدة بيانات دائمة، مصادقة للطلبات، وإجراءات حماية إضافية.

## 7. رسائل جاهزة لتجربة البوت

| الرسالة | النتيجة المتوقعة |
| --- | --- |
| /start | رسالة ترحيب وقائمة وظائف البوت |
| حالة الطلب | يطلب رقم الطلب |
| طلب 1001 | قيد التجهيز |
| Order 1002 | Shipped |
| طلب 1003 | تم التسليم |
| طلب 1004 | ملغى |
| طلب 9999 | غير موجود في البيانات التجريبية |
| أوقات الدوام | السبت–الخميس، 9 صباحاً–6 مساءً |
| المنتجات والأسعار | قائمة المنتجات التجريبية |
| كم سعر الشاحن؟ | تفاصيل الشاحن |
| شكوى: السماعة لا تعمل | رقم متابعة جديد BH-... محفوظ محلياً |
| Business hours | English response |

## 8. الاختبارات

من مجلد المشروع:

```cmd
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

الاختبارات تحاكي Telegram API دون استعمال توكن حقيقي. الاختبار النهائي للاتصال الفعلي يكون بعد إنشاء البوت وتسجيل عنوان Webhook العام.

## 9. أهم الملفات

- `app.py`: خادم Flask ومسارات الصفحة وWeb Chat وTelegram Webhook.
- `bot.py`: تصنيف الرسائل، الردود وتخزين الشكاوى.
- `data.py`: المنتجات وحالات الطلبات التجريبية.
- `webhook.py`: تسجيل أو فحص أو حذف عنوان Webhook.
- `templates/index.html`: واجهة المتجر.
- `static/style.css` و`static/chat.js`: التصميم والتفاعل.
- `render.yaml`: إعداد نشر اختياري على Render.
- `requirements.txt`: المكتبات المطلوبة.
- `.env.example`: نموذج إعدادات بلا أسرار.
- `.gitignore`: يمنع رفع الأسرار والملفات المحلية.
- `tests/test_app.py`: الاختبارات الآلية.

### روابط التوثيق

- Telegram Bot API: https://core.telegram.org/bots/api#setwebhook
- ngrok: https://ngrok.com/docs/start
- Render Flask: https://render.com/docs/deploy-flask
- Render environment variables: https://render.com/docs/configure-environment-variables
- GitHub: https://docs.github.com/en/repositories/creating-and-managing-repositories/adding-locally-hosted-code-to-github

هذا متجر تعليمي: المنتجات والأسعار وساعات العمل والطلبات بيانات افتراضية قابلة للتعديل. لا يستعمل بوابة دفع ولا بيانات عملاء حقيقية.

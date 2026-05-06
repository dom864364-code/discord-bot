# 🎬 بوت الأفلام — Discord Movie Bot

بوت ديسكورد للأفلام والمسلسلات مع دعم كامل للغة العربية وجلسات المشاهدة الجماعية!

---

## ⚡ الأوامر

| الأمر | الوصف |
|-------|-------|
| `/فيلم [اسم]` | ابحث عن فيلم وشوف تفاصيله كاملة بالعربي |
| `/مسلسل [اسم]` | ابحث عن مسلسل وشوف تفاصيله |
| `/جلسة [اسم]` | ابدأ جلسة مشاهدة جماعية في الڤويس |
| `/ترند` | شوف أكثر الأفلام مشاهدة هالأسبوع |
| `/مساعدة` | قائمة جميع الأوامر |

---

## 🚀 طريقة التثبيت

### الخطوة 1 — إنشاء بوت ديسكورد

1. افتح [Discord Developer Portal](https://discord.com/developers/applications)
2. اضغط **New Application** وسمّيه
3. روح على **Bot** من القائمة اليسرى
4. اضغط **Add Bot** ثم **Reset Token** وانسخ التوكن
5. فعّل هذي الصلاحيات تحت **Privileged Gateway Intents**:
   - ✅ Message Content Intent
   - ✅ Server Members Intent
6. روح على **OAuth2 > URL Generator**:
   - Scopes: ✅ `bot` + ✅ `applications.commands`
   - Bot Permissions: ✅ `Send Messages`, `Embed Links`, `Use Slash Commands`, `Connect`, `Speak`
7. افتح الرابط المولّد وأضف البوت لسيرفرك

---

### الخطوة 2 — الحصول على TMDB API Key (مجاني)

1. سجّل حساب على [themoviedb.org](https://www.themoviedb.org/signup)
2. روح على **Settings > API**
3. اطلب **API Key (v3 auth)**
4. انسخ المفتاح

---

### الخطوة 3 — تثبيت وتشغيل البوت

```bash
# تأكد عندك Python 3.10+
python --version

# ثبّت المكتبات
pip install -r requirements.txt

# انسخ ملف الإعدادات
cp .env.example .env

# افتح .env وحط توكن البوت ومفتاح TMDB
nano .env   # أو افتحه بأي محرر نصوص

# شغّل البوت!
python bot.py
```

---

### ملف `.env` يكون كذا:

```
DISCORD_TOKEN=MTExxx...  ← توكنك هنا
TMDB_API_KEY=abc123...   ← مفتاح TMDB هنا
```

---

## 🍿 طريقة استخدام جلسة المشاهدة

1. ادخل روم **ڤويس** في سيرفرك
2. في أي شانيل نص اكتب `/فيلم Interstellar`
3. اضغط زر **🍿 ابدأ جلسة مشاهدة!**
4. البوت يرسل إعلان للكل ويطلب منهم يدخلون الڤويس
5. شارك شاشتك وابدأ الفيلم! 🎬

---

## 🛠️ المتطلبات

- Python 3.10 أو أحدث
- مكتبة discord.py 2.3+
- حساب TMDB (مجاني)
- بوت ديسكورد مع الصلاحيات الصحيحة

---

> صُنع بـ ❤️ للجلسات العائلية والأصحاب

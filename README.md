# Telegram Bot — Lyrics + Insho Yozish

## 1. Kerakli API kalitlarni olish

### a) Telegram Bot Token
1. Telegramda **@BotFather** ga yozing
2. `/newbot` buyrug'ini yuboring, bot nomini va username'ini bering
3. Sizga token beradi (masalan: `123456:ABC-DEF...`) — shuni saqlab qo'ying

### b) AudD.io kalit (qo'shiqni tanish uchun)
1. https://audd.io ga kiring → "Get API access"
2. Ro'yxatdan o'ting, sizga bepul token beriladi (limitlangan, keyin tarif tanlash kerak bo'lishi mumkin)

### c) Gemini API kalit (bepul, AI uchun)
1. https://aistudio.google.com/apikey ga kiring
2. Google hisobingiz bilan kiring → "Create API key"
3. Bepul tarifda kuniga yetarlicha so'rov limiti bor

## 2. Lokal test qilish

```bash
cd telegram_bot
python -m venv venv
source venv/bin/activate   # Windowsda: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# .env faylini oching va haqiqiy kalitlaringizni kiriting
python bot.py
```

## 3. Render'ga deploy qilish (bepul, 24/7)

1. Kodni GitHub repositoryga yuklang
2. https://render.com → "New +" → "Web Service"
3. GitHub repongizni ulang
4. Sozlamalar:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
   - **Environment** bo'limida quyidagi o'zgaruvchilarni qo'shing:
     - `TELEGRAM_TOKEN`
     - `AUDD_API_KEY`
     - `GEMINI_API_KEY`
     - `GEMINI_MODEL` = `gemini-2.0-flash`
5. "Create Web Service" tugmasini bosing — Render sizga bir `.onrender.com` URL beradi

### Botni "uxlab qolishdan" saqlash
Render'ning bepul tarifi 15 daqiqa harakatsizlikdan keyin serverni "uxlatadi". Buni oldini olish uchun:
1. https://uptimerobot.com ga ro'yxatdan o'ting (bepul)
2. "Add New Monitor" → HTTP(s) → Render bergan URL'ni kiriting
3. Har 5 daqiqada bir marta "ping" qilib turadi — bot doimo tirik turadi

## 4. Loyiha tuzilishi

```
telegram_bot/
├── bot.py            # Asosiy bot logikasi (menu, handlerlar)
├── ai_service.py      # Gemini API: tarjima, xulosa, insho yozish
├── audio_service.py   # AudD (qo'shiq tanish) + lyrics.ovh (matn olish)
├── config.py           # Sozlamalar va API kalitlari
├── requirements.txt
└── .env.example
```

## 5. Eslatma — mualliflik huquqi

Lyrics `lyrics.ovh` nomli ochiq, bepul agregatordan olinadi (AI o'zi lyrics
"o'ylab topmaydi" — bu noaniq va huquqiy jihatdan xavfli bo'lar edi).
Botni shaxsiy yoki kichik guruh darajasida ishlatish tavsiya etiladi;
katta auditoriyaga ochiq tarqatishda mualliflik huquqi masalalarini
o'zingiz nazorat qilishingiz kerak bo'ladi.

## 6. Keyingi qadamlar (xohlasangiz qo'shib beraman)

- Insho/lyrics natijalarini PDF yoki Word fayl qilib yuborish
- Foydalanuvchi tilini eslab qolish (doim shu tilda javob berish)
- Ko'p tilli to'liq interfeys (menu matnlari ham tarjima qilingan)
- Statistika/admin panel (nechta foydalanuvchi, nechta so'rov)

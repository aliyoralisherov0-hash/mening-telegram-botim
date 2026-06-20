import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")
AUDD_API_KEY = os.getenv("AUDD_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Gemini model nomi - Google AI Studio'da yangi modellar chiqsa shu yerdan o'zgartirasiz
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# Render / Railway PORT (keep-alive Flask server uchun)
PORT = int(os.getenv("PORT", "10000"))

# Telegram xabar uzunligi limiti
TELEGRAM_MAX_LEN = 4000

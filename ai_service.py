"""
Gemini API bilan ishlovchi servis.
Bu fayl: lyrics tarjimasi, qisqacha mazmun va insho yozish funksiyalarini o'z ichiga oladi.
Hech qanday "AI tomonidan yaratildi" degan belgi qo'shilmaydi - natija toza ko'rinishda qaytariladi.
"""
import requests
from config import GEMINI_API_KEY, GEMINI_MODEL

GEMINI_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
)


def _call_gemini(prompt: str, temperature: float = 0.7, max_tokens: int = 4096) -> str:
    """Gemini API'ga so'rov yuboradi va matn javobini qaytaradi."""
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        },
    }
    resp = requests.post(GEMINI_URL, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError):
        return "Kechirasiz, javob olishda xatolik yuz berdi. Birozdan so'ng qayta urinib ko'ring."


def translate_lyrics(lyrics: str, target_lang: str) -> str:
    """target_lang: 'uz', 'en', 'ru'"""
    lang_names = {"uz": "o'zbek", "en": "ingliz", "ru": "rus"}
    lang_name = lang_names.get(target_lang, "o'zbek")
    prompt = (
        f"Quyidagi qo'shiq matnini {lang_name} tiliga to'liq va tabiiy tarzda tarjima qil. "
        f"She'riy ohangni saqlashga harakat qil, lekin ma'noni aniq yetkaz. "
        f"Faqat tarjima matnini qaytar, boshqa hech qanday izoh, sarlavha yoki kirish so'zlari qo'shma:\n\n"
        f"{lyrics}"
    )
    return _call_gemini(prompt, temperature=0.5)


def summarize_lyrics(lyrics: str, lang: str = "uz") -> str:
    lang_names = {"uz": "o'zbek", "en": "ingliz", "ru": "rus"}
    lang_name = lang_names.get(lang, "o'zbek")
    prompt = (
        f"Quyidagi qo'shiq matnining qisqacha mazmunini va asosiy g'oyasini "
        f"{lang_name} tilida 3-5 jumlada tushuntir. Qo'shiq nimani his qildiradi, "
        f"qanday voqea yoki tuyg'u haqida ekanini yoz. Faqat mazmunni yoz, boshqa izoh kerakmas:\n\n"
        f"{lyrics}"
    )
    return _call_gemini(prompt, temperature=0.6, max_tokens=600)


def generate_essay(topic: str, word_count: int, lang: str = "uz") -> str:
    lang_names = {"uz": "o'zbek", "en": "ingliz", "ru": "rus"}
    lang_name = lang_names.get(lang, "o'zbek")
    prompt = (
        f"Sen professional yozuvchisan. '{topic}' mavzusida {lang_name} tilida, "
        f"taxminan {word_count} so'zdan iborat MUKAMMAL daraja insho yoz.\n\n"
        f"Talablar:\n"
        f"1. Inshoning tuzilishi aniq bo'lsin: kirish (hook bilan boshlanadigan), "
        f"asosiy qism (kamida 2-4 paragraf, har biri alohida fikr/argumentni ochib beruvchi), "
        f"va xulosa (fikrlarni umumlashtiruvchi, ta'sirli).\n"
        f"2. Til boy, ravon va akademik darajada bo'lsin, lekin tabiiy o'qilsin.\n"
        f"3. Aniq misollar, dalillar yoki tasvirlar ishlatib, insho jonli va ishonarli bo'lsin.\n"
        f"4. So'zlar soni ko'rsatilgan {word_count} ga imkon qadar yaqin bo'lsin (±10%).\n"
        f"5. Insho matnidan oldin yoki keyin hech qanday izoh, sarlavha tushuntirish, "
        f"yoki 'mana sizning inshoyingiz' kabi gaplar yozma - faqat sof, tayyor insho matnini ber. "
        f"Insho sarlavhasini eng boshiga qo'y.\n"
    )
    return _call_gemini(prompt, temperature=0.8, max_tokens=4096)

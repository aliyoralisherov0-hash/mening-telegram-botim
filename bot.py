import os
import logging
import tempfile
from threading import Thread

from flask import Flask
from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

from config import TELEGRAM_TOKEN, PORT, TELEGRAM_MAX_LEN
import ai_service
import audio_service

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# ---------- Menu tugmalari ----------
BTN_LYRICS = "🎵 Qo'shiq lyrics"
BTN_ESSAY = "✍️ Insho yozish"
BTN_HELP = "ℹ️ Yordam"

MAIN_MENU = ReplyKeyboardMarkup(
    [[BTN_LYRICS, BTN_ESSAY], [BTN_HELP]],
    resize_keyboard=True,
)

LANG_NAMES = {"uz": "🇺🇿 O'zbek", "en": "🇬🇧 English", "ru": "🇷🇺 Русский"}


def split_text(text: str, limit: int = TELEGRAM_MAX_LEN):
    """Uzun matnni Telegram limitiga moslab bo'laklarga bo'ladi."""
    parts = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        if cut == -1:
            cut = limit
        parts.append(text[:cut])
        text = text[cut:]
    if text:
        parts.append(text)
    return parts


async def send_long(update_or_msg, text: str, reply_markup=None):
    parts = split_text(text)
    for i, part in enumerate(parts):
        markup = reply_markup if i == len(parts) - 1 else None
        await update_or_msg.reply_text(part, reply_markup=markup)


# ---------- /start ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Assalomu alaykum! 👋\n\n"
        "Men sizga quyidagi narsalarda yordam bera olaman:\n\n"
        f"{BTN_LYRICS} — qo'shiq audiosini yuboring, lyricsini topib, "
        "tarjima va qisqacha mazmunini ham aytib beraman.\n\n"
        f"{BTN_ESSAY} — mavzu bering, men siz uchun mukammal insho yozaman.\n\n"
        "Quyidagi menyudan kerakli bo'limni tanlang 👇",
        reply_markup=MAIN_MENU,
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📌 Qanday ishlataman?\n\n"
        f"1️⃣ {BTN_LYRICS} tugmasini bosing, so'ng menga qo'shiqni audio "
        "yoki voice fayl sifatida yuboring.\n"
        "2️⃣ Men qo'shiqni tanib, original tilidagi to'liq matnini topib beraman.\n"
        "3️⃣ Lyrics tagidagi tugmalar orqali tarjima (uz/en/ru) yoki qisqacha "
        "mazmunini olishingiz mumkin.\n\n"
        f"4️⃣ {BTN_ESSAY} tugmasini bosib, mavzuni yozing, so'ng so'zlar sonini "
        "va tilni tanlang — men siz uchun to'liq, rejali insho yozib beraman.",
        reply_markup=MAIN_MENU,
    )


# ---------- Matnli xabarlar (menu + insho oqimi) ----------
async def text_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    mode = context.user_data.get("mode")

    if text == BTN_LYRICS:
        context.user_data["mode"] = "awaiting_audio"
        await update.message.reply_text(
            "🎧 Qo'shiqning audio yoki voice faylini yuboring, men tanib, "
            "lyricsini topib beraman."
        )
        return

    if text == BTN_ESSAY:
        context.user_data["mode"] = "essay_topic"
        await update.message.reply_text(
            "✍️ Insho mavzusini yozing.\n\nMasalan: \"Ekologik muammolar va ularning yechimi\""
        )
        return

    if text == BTN_HELP:
        await help_cmd(update, context)
        return

    if mode == "essay_topic":
        context.user_data["essay_topic"] = text
        context.user_data["mode"] = "essay_wordcount"
        await update.message.reply_text(
            "📏 Insho necha so'zdan iborat bo'lishi kerak? (masalan: 300)"
        )
        return

    if mode == "essay_wordcount":
        if not text.isdigit() or int(text) < 50:
            await update.message.reply_text(
                "Iltimos, 50 dan katta bo'lgan butun son kiriting (masalan: 300)."
            )
            return
        context.user_data["essay_wordcount"] = int(text)
        context.user_data["mode"] = "essay_lang"
        kb = InlineKeyboardMarkup(
            [[InlineKeyboardButton(name, callback_data=f"essay_{code}")]
             for code, name in LANG_NAMES.items()]
        )
        await update.message.reply_text("🌐 Qaysi tilda yozay?", reply_markup=kb)
        return

    # Default holat
    await update.message.reply_text(
        "Quyidagi menyudan kerakli bo'limni tanlang 👇", reply_markup=MAIN_MENU
    )


# ---------- Audio/voice xabarlar ----------
async def audio_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    file_obj = msg.audio or msg.voice or msg.document
    if not file_obj:
        return

    status = await msg.reply_text("🎧 Qo'shiq tahlil qilinmoqda, biroz kuting...")

    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = os.path.join(tmpdir, "song.ogg")
        tg_file = await file_obj.get_file()
        await tg_file.download_to_drive(file_path)

        try:
            artist, title = audio_service.recognize_song(file_path)
        except Exception as e:
            logger.exception("AudD xatosi")
            await status.edit_text(
                "❌ Qo'shiqni aniqlashda xatolik yuz berdi. Birozdan so'ng qayta urinib ko'ring."
            )
            return

    if not artist or not title:
        await status.edit_text(
            "😕 Afsuski, bu qo'shiqni tanib bo'lmadi. Boshqa, aniqroq audio bilan urinib ko'ring."
        )
        return

    lyrics = audio_service.get_lyrics(artist, title)

    if not lyrics:
        await status.edit_text(
            f"🎵 *{title}* — {artist}\n\n"
            "Lyricsini bazada topa olmadim. Afsuski bu qo'shiq uchun matn mavjud emas.",
            parse_mode="Markdown",
        )
        return

    context.user_data["lyrics"] = lyrics
    context.user_data["song"] = f"{title} — {artist}"

    await status.edit_text(f"✅ Topildi: *{title}* — {artist}", parse_mode="Markdown")

    kb = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🌐 Tarjima", callback_data="translate_menu")],
            [InlineKeyboardButton("📝 Qisqacha mazmun", callback_data="summary")],
        ]
    )
    await send_long(msg, lyrics, reply_markup=kb)


# ---------- Inline tugmalar ----------
async def callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # --- Lyrics tarjima menyusi ---
    if data == "translate_menu":
        kb = InlineKeyboardMarkup(
            [[InlineKeyboardButton(name, callback_data=f"tr_{code}")]
             for code, name in LANG_NAMES.items()]
        )
        await query.message.reply_text("Qaysi tilga tarjima qilay?", reply_markup=kb)
        return

    if data.startswith("tr_"):
        lang = data.split("_", 1)[1]
        lyrics = context.user_data.get("lyrics")
        if not lyrics:
            await query.message.reply_text("Avval qo'shiq yuboring 🙂")
            return
        status = await query.message.reply_text("🌐 Tarjima qilinmoqda...")
        translated = ai_service.translate_lyrics(lyrics, lang)
        await status.delete()
        await send_long(query.message, translated)
        return

    if data == "summary":
        lyrics = context.user_data.get("lyrics")
        if not lyrics:
            await query.message.reply_text("Avval qo'shiq yuboring 🙂")
            return
        status = await query.message.reply_text("📝 Mazmuni tayyorlanmoqda...")
        summary = ai_service.summarize_lyrics(lyrics, lang="uz")
        await status.delete()
        await query.message.reply_text(summary)
        return

    # --- Insho tili tanlandi ---
    if data.startswith("essay_"):
        lang = data.split("_", 1)[1]
        topic = context.user_data.get("essay_topic")
        wordcount = context.user_data.get("essay_wordcount")
        if not topic or not wordcount:
            await query.message.reply_text("Iltimos, qaytadan boshlang: ✍️ Insho yozish")
            return

        status = await query.message.reply_text(
            f"✍️ \"{topic}\" mavzusida {wordcount} so'zlik insho yozilmoqda..."
        )
        essay = ai_service.generate_essay(topic, wordcount, lang)
        await status.delete()
        await send_long(query.message, essay, reply_markup=MAIN_MENU)

        context.user_data["mode"] = None
        return


def run_flask():
    """Render kabi platformalarda doim 'tirik' turishi uchun yengil web server."""
    app = Flask(__name__)

    @app.route("/")
    def home():
        return "Bot ishlamoqda ✅"

    app.run(host="0.0.0.0", port=PORT)


def main():
    Thread(target=run_flask, daemon=True).start()

    application = Application.builder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_cmd))
    application.add_handler(MessageHandler(filters.AUDIO | filters.VOICE, audio_router))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_router))
    application.add_handler(CallbackQueryHandler(callback_router))

    logger.info("Bot ishga tushdi (polling)...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    import asyncio
    asyncio.set_event_loop(asyncio.new_event_loop())
    main()

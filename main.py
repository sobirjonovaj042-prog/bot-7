import os
import telebot
from telebot import types

TOKEN = ""
bot = telebot.TeleBot(TOKEN)

MUSIC_FILE = "musiqa.mp3"
VIDEO_FILE = "video.mp4"
LYRICS_FILE = "qoshiq_matni.txt"

user_scores = {}

QUIZ_QUESTIONS = [
    {
        "question": "1. Python tili qaysi yili yaratilgan?",
        "options": ["1991-yil", "2000-yil", "1995-yil"],
        "answer": 0,
    },
    {
        "question": "2. Telegram bot yaratish uchun qaysi kutubxona ishlatiladi?",
        "options": ["Django", "pyTelegramBotAPI (telebot)", "NumPy"],
        "answer": 1,
    },
    {
        "question": "3. Musiqa fayllarining kengaytmasi qanday bo'ladi?",
        "options": [".mp4", ".txt", ".mp3"],
        "answer": 2,
    },
]


@bot.message_handler(commands=["start"])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🎵 Musiqa", "🎬 Video", "📝 Qo'shiq matni")
    markup.add("📰 Yangiliklar", "🧠 Savol-javob (Test)")

    bot.send_message(
        message.chat.id,
        "Salom! Asosiy menyuga xush kelibsiz. Kerakli bo'limni tanlang:",
        reply_markup=markup,
    )


@bot.message_handler(commands=["about"])
def about(message):
    bot.send_message(
        message.chat.id,
        "Bot haqida ma'lumot: Ushbu bot orqali media fayllarni yuklab olish, yangiliklarni o'qish va test yechish imkoniyati bor.",
    )


@bot.message_handler(content_types=["audio"])
def get_music(message):
    file_info = bot.get_file(message.audio.file_id)
    downloaded_file = bot.download_file(file_info.file_path)

    with open(MUSIC_FILE, "wb") as new_file:
        new_file.write(downloaded_file)

    bot.reply_to(message, f"✅ Musiqa '{MUSIC_FILE}' nomi bilan saqlandi!")


@bot.message_handler(content_types=["text"])
def handle_text(message):
    chat_id = message.chat.id

    if message.text == "🎵 Musiqa":
        markup_down = types.InlineKeyboardMarkup()
        btn_download = types.InlineKeyboardButton(
            "📥 Musiqani yuklab olish", callback_data="dl_music"
        )
        markup_down.add(btn_download)
        bot.send_message(
            chat_id,
            "Musiqa bo'limi tanlandi. Yuklab olish uchun tugmani bosing:",
            reply_markup=markup_down,
        )

    elif message.text == "🎬 Video":
        markup_down = types.InlineKeyboardMarkup()
        btn_download = types.InlineKeyboardButton(
            "📥 Videoni yuklab olish", callback_data="dl_video"
        )
        markup_down.add(btn_download)
        bot.send_message(
            chat_id,
            "Video bo'limi tanlandi. Yuklab olish uchun tugmani bosing:",
            reply_markup=markup_down,
        )

    elif message.text == "📝 Qo'shiq matni":
        markup_down = types.InlineKeyboardMarkup()
        btn_download = types.InlineKeyboardButton(
            "📥 Matnni yuklab olish", callback_data="dl_text"
        )
        markup_down.add(btn_download)
        bot.send_message(
            chat_id,
            "Qo'shiq matni bo'limi tanlandi. Yuklab olish uchun tugmani bosing:",
            reply_markup=markup_down,
        )

    elif message.text == "📰 Yangiliklar":
        news_text = (
            "📰 *Bugungi so'nggi yangiliklar:*\n\n"
            "1. Botimizga yangi Savol-javob (Test) bo'limi qo'shildi! 🚀\n"
            "2. Endi musiqa va videolarni osonroq yuklab olishingiz mumkin.\n"
            "3. O'quv loyihalari bo'yicha yangilanishlar davom etmoqda."
        )
        bot.send_message(chat_id, news_text, parse_mode="Markdown")

    elif message.text == "🧠 Savol-javob (Test)":
        user_scores[chat_id] = 0
        send_quiz_question(chat_id, 0)


def send_quiz_question(chat_id, q_idx):
    if q_idx < len(QUIZ_QUESTIONS):
        q = QUIZ_QUESTIONS[q_idx]
        markup = types.InlineKeyboardMarkup()

        for opt_idx, opt_text in enumerate(q["options"]):
            cbd = f"quiz_{q_idx}_{opt_idx}"
            markup.add(types.InlineKeyboardButton(opt_text, callback_data=cbd))

        bot.send_message(
            chat_id,
            f"🧠 *Test savoli:* \n\n{q['question']}",
            reply_markup=markup,
            parse_mode="Markdown",
        )
    else:
        score = user_scores.get(chat_id, 0)
        total = len(QUIZ_QUESTIONS)
        bot.send_message(
            chat_id,
            f"🎉 *Test yakunlandi!*\n\nSiz {total} ta savoldan *{score}* tasiga to'g'ri javob berdingiz.",
            parse_mode="Markdown",
        )


@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    chat_id = call.message.chat.id

    if call.data == "dl_music":
        if os.path.exists(MUSIC_FILE) and os.path.getsize(MUSIC_FILE) > 0:
            with open(MUSIC_FILE, "rb") as audio:
                bot.send_audio(chat_id, audio, caption="🎵 Mana musiqa!")
        else:
            bot.send_message(
                chat_id, f"❌ '{MUSIC_FILE}' topilmadi yoki bo'sh. Avval musiqa yuboring."
            )

    elif call.data == "dl_video":
        if os.path.exists(VIDEO_FILE) and os.path.getsize(VIDEO_FILE) > 0:
            with open(VIDEO_FILE, "rb") as video:
                bot.send_video(chat_id, video, caption="🎬 Mana video!")
        else:
            bot.send_message(chat_id, f"❌ '{VIDEO_FILE}' topilmadi.")

    elif call.data == "dl_text":
        if os.path.exists(LYRICS_FILE) and os.path.getsize(LYRICS_FILE) > 0:
            with open(LYRICS_FILE, "rb") as doc:
                bot.send_document(chat_id, doc, caption="📝 Mana matn!")
        else:
            bot.send_message(chat_id, f"❌ '{LYRICS_FILE}' topilmadi.")

    elif call.data.startswith("quiz_"):
        _, q_idx_str, opt_idx_str = call.data.split("_")
        q_idx = int(q_idx_str)
        opt_idx = int(opt_idx_str)

        correct_ans = QUIZ_QUESTIONS[q_idx]["answer"]

        if opt_idx == correct_ans:
            user_scores[chat_id] = user_scores.get(chat_id, 0) + 1
            bot.answer_callback_query(call.id, "✅ To'g'ri javob!")
        else:
            bot.answer_callback_query(call.id, "❌ Noto'g'ri javob!")

        send_quiz_question(chat_id, q_idx + 1)


bot.polling(non_stop=True)
import json
import random
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

BOT_TOKEN = "9274113770:AAEDF8knSN86iFuFoaO7ttFGZBaTxamCbC0"
TESTS_FILE = "tests.json"
SESSION_SIZE = 35  # Har safar nechta tasodifiy savol tushishi (450 ta uchun 450 yozing)
LETTERS = ["A", "B", "C", "D"]


def load_tests():
    with open(TESTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


TESTS = load_tests()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("Preclinical Restorative Dentistry 1", callback_data="subject:1")]
    ])
    await update.message.reply_text("Fanlarni tanlang:", reply_markup=keyboard)


async def handle_subject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    count = min(SESSION_SIZE, len(TESTS))
    context.user_data["order"] = random.sample(range(len(TESTS)), count)
    context.user_data["score"] = 0

    await send_question(query.message.chat_id, context, 0, query.message.message_id)


async def send_question(chat_id: int, context: ContextTypes.DEFAULT_TYPE, pos: int, message_id=None):
    order = context.user_data.get("order", [])
    if pos >= len(order):
        score = context.user_data.get("score", 0)
        restart_btn = InlineKeyboardMarkup([
            [InlineKeyboardButton("Fanlarni tanlash 🔄", callback_data="subject:1")]
        ])
        await context.bot.send_message(
            chat_id=chat_id,
            text=f"🎉 Test yakunlandi!\nNatija: {score} / {len(order)}\n\nQayta boshlash uchun /start bosing.",
            reply_markup=restart_btn
        )
        return

    q_idx = order[pos]
    q = TESTS[q_idx]

    options_text = "\n".join(
        f"{LETTERS[i]}) {opt}" for i, opt in enumerate(q["options"])
    )
    text = f"Savol {pos + 1} / {len(order)}:\n\n{q['question']}\n\n{options_text}"

    buttons = [
        [
            InlineKeyboardButton("A", callback_data=f"ans:{pos}:0"),
            InlineKeyboardButton("B", callback_data=f"ans:{pos}:1"),
        ],
        [
            InlineKeyboardButton("C", callback_data=f"ans:{pos}:2"),
            InlineKeyboardButton("D", callback_data=f"ans:{pos}:3"),
        ],
    ]
    markup = InlineKeyboardMarkup(buttons)

    if message_id:
        await context.bot.edit_message_text(chat_id=chat_id, message_id=message_id, text=text, reply_markup=markup)
    else:
        await context.bot.send_message(chat_id=chat_id, text=text, reply_markup=markup)


async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    _, pos_str, chosen_str = query.data.split(":")
    pos, chosen = int(pos_str), int(chosen_str)

    order = context.user_data.get("order", [])
    if pos >= len(order):
        await query.answer("Yangi test boshlash uchun /start bosing.")
        return

    q = TESTS[order[pos]]
    correct = q["correct"]

    if chosen == correct:
        context.user_data["score"] = context.user_data.get("score", 0) + 1
        await query.answer("✅ To'g'ri javob!", show_alert=False)
        status = f"✅ To'g'ri! ({LETTERS[correct]}) {q['options'][correct]}"
    else:
        await query.answer("❌ Noto'g'ri javob!", show_alert=False)
        status = (
            f"❌ Noto'g'ri.\n"
            f"Sizning javobingiz: {LETTERS[chosen]}) {q['options'][chosen]}\n"
            f"✅ To'g'ri javob: {LETTERS[correct]}) {q['options'][correct]}"
        )

    options_text = "\n".join(
        f"{LETTERS[i]}) {opt}" for i, opt in enumerate(q["options"])
    )
    next_btn = InlineKeyboardMarkup([
        [InlineKeyboardButton("Keyingi savol ➡️", callback_data=f"next:{pos + 1}")]
    ])
    await query.edit_message_text(
        f"Savol {pos + 1} / {len(order)}:\n\n{q['question']}\n\n{options_text}\n\n{status}",
        reply_markup=next_btn
    )


async def handle_next(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    next_pos = int(query.data.split(":")[1])
    await send_question(query.message.chat_id, context, next_pos, query.message.message_id)


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_subject, pattern=r"^subject:"))
    app.add_handler(CallbackQueryHandler(handle_answer, pattern=r"^ans:"))
    app.add_handler(CallbackQueryHandler(handle_next, pattern=r"^next:"))
    print("Bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    main()
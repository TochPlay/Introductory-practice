from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import database
import asyncio

TOKEN = "8713772799:AAEY4_kJ23Y5cw8KE9k4GNEJ9AYhUpQMQ54"

user_states = {}


# клавіатури
def main_keyboard(lang):
    if lang == "en":
        return ReplyKeyboardMarkup([
            ["➕ Add note"],
            ["📄 Notes", "👤 Profile"],
            ["⏰ Reminder", "🌐 Language"],
            ["🗑 Clear"]
        ], resize_keyboard=True)
    else:
        return ReplyKeyboardMarkup([
            ["➕ Додати нотатку"],
            ["📄 Нотатки", "👤 Профіль"],
            ["⏰ Нагадування", "🌐 Мова"],
            ["🗑 Очистити"]
        ], resize_keyboard=True)


def confirm_keyboard():
    return ReplyKeyboardMarkup([["✅ Так", "❌ Ні"], ["✅ Yes", "❌ No"]], resize_keyboard=True)


# старт
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.message.from_user.id
    user_id = database.get_or_create_user(tg_id)
    lang = database.get_language(user_id)

    await update.message.reply_text(
        "👋 Welcome!" if lang == "en" else "👋 Привіт!",
        reply_markup=main_keyboard(lang)
    )


# нагадування
async def reminder(update, minutes, text):
    await asyncio.sleep(minutes * 60)
    await update.message.reply_text(f"⏰ {text}")


# головна логіка
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    tg_id = update.message.from_user.id
    user_id = database.get_or_create_user(tg_id)
    lang = database.get_language(user_id)

    # режим додавання
    if user_states.get(user_id) == "add":
        if ":" in text:
            cat, note = text.split(":", 1)
            database.add_note(user_id, note.strip(), cat.strip())
        else:
            database.add_note(user_id, text)

        user_states[user_id] = None
        await update.message.reply_text("Saved ✅" if lang == "en" else "Збережено ✅")
        return

    # підтвердження
    if user_states.get(user_id) == "confirm":
        if text.lower() in ["так", "yes", "✅ так", "✅ yes"]:
            database.clear_notes(user_id)
            await update.message.reply_text("Cleared 🗑" if lang == "en" else "Видалено 🗑")
        else:
            await update.message.reply_text("Canceled ❌" if lang == "en" else "Скасовано ❌")

        user_states[user_id] = None
        return

    # кнопки
    if text in ["➕ Додати нотатку", "➕ Add note"]:
        user_states[user_id] = "add"
        await update.message.reply_text(
            "Write note (category:text)" if lang == "en"
            else "Введи нотатку (категорія:текст)"
        )

    elif text in ["📄 Нотатки", "📄 Notes"]:
        notes = database.get_notes(user_id)

        if not notes:
            await update.message.reply_text("No notes ❌" if lang == "en" else "Немає нотаток ❌")
            return

        result = ""
        for n in notes:
            result += f"{n[0]}. [{n[2]}] {n[1]}\n"

        await update.message.reply_text(result)

    elif text in ["👤 Профіль", "👤 Profile"]:
        await update.message.reply_text(
            f"ID: {user_id}\nTG: {tg_id}"
        )

    elif text in ["🗑 Очистити", "🗑 Clear"]:
        user_states[user_id] = "confirm"
        await update.message.reply_text(
            "Are you sure?" if lang == "en" else "Ти впевнений?",
            reply_markup=confirm_keyboard()
        )

    elif text in ["🌐 Мова", "🌐 Language"]:
        new_lang = "en" if lang == "ua" else "ua"
        database.set_language(user_id, new_lang)

        await update.message.reply_text(
            "Language changed 🇬🇧" if new_lang == "en" else "Мову змінено 🇺🇦",
            reply_markup=main_keyboard(new_lang)
        )

    elif text in ["⏰ Нагадування", "⏰ Reminder"]:
        await update.message.reply_text(
            "Format: reminder 10 text" if lang == "en"
            else "Формат: нагадати 10 текст"
        )

    elif text.startswith("нагадати") or text.startswith("reminder"):
        parts = text.split(" ", 2)

        if len(parts) < 3:
            return

        minutes = int(parts[1])
        msg = parts[2]

        asyncio.create_task(reminder(update, minutes, msg))

        await update.message.reply_text("Set ⏰" if lang == "en" else "Встановлено ⏰")

    else:
        await update.message.reply_text("Use buttons 👇" if lang == "en" else "Обери дію 👇")


# запуск
app = ApplicationBuilder().token(TOKEN).build()

database.create_tables()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

app.run_polling()
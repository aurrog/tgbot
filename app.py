from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from telegram.ext import CommandHandler

from model import Model
import config

from datetime import datetime


def log_message(user, text, answer):
    with open("bot_logs.txt", "a", encoding="utf-8") as f:
        f.write(
            f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
            f"{user.username} (id={user.id})\n"
            f"Q: {text}\n"
            f"A: {answer}\n"
            f"{'-'*40}\n"
        )


async def user_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    user = update.message.from_user

    if user.id not in users_messages_history:
        users_messages_history[user.id] = []

    print(f'{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} from user {user.username}; id {user.id}')


    messages = [
        {"role": "system", "content": "You are a helpful assistant. Answer briefly and correctly."},
    ] + users_messages_history[user.id] + [{"role": "user", "content": user_text}]

    try:
        answer = generating_model.get_model_answers(messages)
        log_message(user, user_text, answer)

        users_messages_history[user.id].append({"role": "user", "content": user_text})
        users_messages_history[user.id].append({"role": "assistant", "content": answer})
        users_messages_history[user.id] = users_messages_history[user.id][-config.DIALOG_HISTORY_LEN:]

        await update.message.reply_text(answer)
    except Exception as e:
        print(e)
        await update.message.reply_text(config.ERROR_MESSAGE)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Бот с LLM\n"
        "Напишите сообщение - будет короткий ответ\n"
        "Команды:\n"
        "/help - помощь\n"
        "/clear - очистить историю\n"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Напишите вопрос и будет ответ"
        "Команды:"
    )


async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    users_messages_history[user.id] = []

    await update.message.reply_text(
        "История диалога очищена."
    )


# model = Model()
users_messages_history = {}

generating_model = Model(config.MODEL_NAME, config.HF_TOKEN)


if __name__ == "__main__":
    app = ApplicationBuilder().token(config.TGBOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("clear", clear_command))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, user_answer))

    print("Bot is running...")
    app.run_polling()


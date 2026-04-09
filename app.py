from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
# import torch

from transformers import pipeline

from config import *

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


class Model:
    def __init__(self):
        self.pipe = pipeline('text-generation',
                             model=MODEL_NAME,
                             # token=HF_TOKEN,
                             # device_map='auto',
                             # torch_dtype=torch.float16
                             )

    def get_answer(self, message):
        messages = [
            {"role": "system", "content": "Answer briefly in 1-2 complete sentences."},
            {"role": "user", "content": message}
        ]

        response = self.pipe(messages,
                             max_new_tokens=70,
                             temperature=0.7,
                             top_p=0.9,
                             do_sample=True,
                             eos_token_id=self.pipe.tokenizer.eos_token_id,
                             repetition_penalty=1.1)
        # print(response)
        return response[0]['generated_text'][-1]['content']


async def user_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    user = update.message.from_user

    answer = model.get_answer(user_text)

    log_message(user, user_text, answer)
    await update.message.reply_text(answer)


model = Model()


if __name__ == "__main__":
    app = ApplicationBuilder().token(TGBOT_TOKEN).build()

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, user_answer))

    print("Bot is running...")
    app.run_polling()


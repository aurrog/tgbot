from dotenv import load_dotenv
import os

load_dotenv()

TGBOT_TOKEN = os.getenv("TGBOT_TOKEN")
HF_TOKEN = os.getenv("HF_TOKEN")
MODEL_NAME = os.getenv("MODEL_NAME")

ERROR_MESSAGE = 'Произошла ошибка при обработке запроса. Попробуйте позже'
DIALOG_HISTORY_LEN = 6
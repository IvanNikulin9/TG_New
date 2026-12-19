"""Загрузка настроек приложения."""

import os

from dotenv import load_dotenv


def get_bot_token() -> str:
    """Возвращает токен Telegram-бота."""
    load_dotenv()

    token = os.getenv("BOT_TOKEN")

    if not token:
        raise ValueError("Переменная BOT_TOKEN не задана")

    return token

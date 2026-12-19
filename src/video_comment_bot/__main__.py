"""Точка входа в приложение."""

import asyncio

from aiogram import Bot, Dispatcher

from video_comment_bot.bot.commands import set_commands
from video_comment_bot.bot.handlers import router
from video_comment_bot.config import get_bot_token


async def main() -> None:
    """Инициализирует и запускает Telegram-бота."""
    try:
        token = get_bot_token()
    except ValueError as error:
        raise SystemExit(str(error)) from error

    bot = Bot(token=token)
    dispatcher = Dispatcher()

    dispatcher.include_router(router)

    await set_commands(bot)

    print("Telegram-бот запущен")

    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

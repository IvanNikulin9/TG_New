"""Обработчики сообщений Telegram-бота."""

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message) -> None:
    """Обрабатывает команду /start."""
    await message.answer(
        "Привет! Я бот для генерации комментариев к видео.\n\n"
        "Отправь мне видео и укажи интересующий тайминг."
    )

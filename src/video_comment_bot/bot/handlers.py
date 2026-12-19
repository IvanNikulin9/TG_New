"""Обработчики сообщений Telegram-бота."""

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message) -> None:
    """Обрабатывает команду /start."""
    await message.answer(
        "Привет! Я бот для генерации комментариев к видео.\n\n"
        "Для начала отправь мне видео.\n"
        "Для просмотра инструкции используй /help."
    )


@router.message(Command("help"))
async def help_handler(message: Message) -> None:
    """Отправляет инструкцию по работе с ботом."""
    await message.answer(
        "Как пользоваться ботом:\n\n"
        "1. Отправь видео.\n"
        "2. Укажи тайминг в формате ММ:СС.\n"
        "3. Получи сгенерированные комментарии.\n\n"
        "Для отмены операции используй /cancel."
    )


@router.message(Command("cancel"))
async def cancel_handler(message: Message) -> None:
    """Обрабатывает команду отмены операции."""
    await message.answer("Сейчас нет активной операции.")

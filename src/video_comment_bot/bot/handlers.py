"""Обработчики сообщений Telegram-бота."""

from pathlib import Path
from uuid import uuid4

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from video_comment_bot.bot.states import VideoStates
from video_comment_bot.bot.storage import remove_video
from video_comment_bot.services.generation_stub import generate_comments
from video_comment_bot.utils.timestamp import (
    parse_timestamp,
    validate_timestamp,
)

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext) -> None:
    """Обрабатывает команду /start."""
    await remove_video(state)
    await state.set_state(VideoStates.waiting_for_video)

    await message.answer(
        "Привет! Я бот для генерации комментариев к видео.\n\n"
        "Для начала отправь мне видео."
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
async def cancel_handler(message: Message, state: FSMContext) -> None:
    """Отменяет текущую операцию пользователя."""
    await remove_video(state)
    await state.set_state(VideoStates.waiting_for_video)

    await message.answer("Операция отменена. Можешь отправить новое видео.")


@router.message(F.video)
async def video_handler(
    message: Message,
    bot: Bot,
    state: FSMContext,
    video_directory: Path,
) -> None:
    """Скачивает видео пользователя и запрашивает тайминг."""
    video = message.video

    if video is None:
        return

    video_path = video_directory / f"{uuid4().hex}.mp4"

    await message.answer("Скачиваю видео...")

    try:
        await bot.download(video, destination=video_path)
    except (TelegramAPIError, OSError):
        video_path.unlink(missing_ok=True)
        await message.answer(
            "Не удалось скачать видео. Попробуй отправить его повторно."
        )
        return

    await remove_video(state)

    await state.update_data(
        video_path=str(video_path),
        duration=video.duration,
    )

    await state.set_state(VideoStates.waiting_for_timestamp)

    minutes, seconds = divmod(int(video.duration), 60)

    await message.answer(
        f"Видео успешно загружено!\n"
        f"Продолжительность: {minutes:02d}:{seconds:02d}\n\n"
        "Укажи тайминг в формате ММ:СС."
    )


@router.message(VideoStates.waiting_for_timestamp, F.text)
async def timestamp_handler(
    message: Message,
    state: FSMContext,
) -> None:
    """Обрабатывает введённый пользователем тайминг."""
    text = message.text

    if text is None:
        return

    data = await state.get_data()
    duration = data.get("duration")

    if not isinstance(duration, (int, float)):
        await message.answer("Сначала отправь видео.")
        await state.set_state(VideoStates.waiting_for_video)
        return

    try:
        timestamp = parse_timestamp(text)
        validate_timestamp(timestamp, duration)
    except ValueError as error:
        await message.answer(f"{error}\nПопробуй указать тайминг повторно.")
        return

    await state.update_data(timestamp=timestamp)

    video_path = data.get("video_path")

    if not isinstance(video_path, str):
        await message.answer("Видеофайл не найден. Отправь видео повторно.")
        await state.set_state(VideoStates.waiting_for_video)
        return

    await message.answer("Генерирую комментарии...")

    try:
        comments = await generate_comments(
            Path(video_path),
            timestamp,
        )
    except (OSError, ValueError):
        await message.answer("Не удалось сгенерировать комментарии.")
        return

    formatted_comments = "\n".join(
        f"{index}. {comment}" for index, comment in enumerate(comments, start=1)
    )

    await message.answer(
        f"Тестовые комментарии к моменту {text.strip()}:\n\n"
        f"{formatted_comments}\n\n"
        "Можешь указать другой тайминг."
    )

"""Тесты пакета проекта."""

from video_comment_bot import hello


def test_hello() -> None:
    """Проверяет приветственное сообщение пакета."""
    assert hello() == "Hello from video-comment-bot!"

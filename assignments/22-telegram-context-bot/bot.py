"""Telegram-бот с контекстом диалога (aiogram + ProxyAPI / OpenAI)."""

from __future__ import annotations

import asyncio
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.filters import Command
from aiogram.types import BotCommand, ErrorEvent, Message

from api_client import LlmApiClient
from config import (
    BOT_TOKEN,
    LOG_PATH,
    SYSTEM_PROMPT,
    TELEGRAM_PROXY,
    check_config,
)
from context_manager import ContextManager

BASE_DIR = Path(__file__).resolve().parent


def setup_logging() -> None:
    log_file = BASE_DIR / LOG_PATH
    handlers: list[logging.Handler] = [
        logging.StreamHandler(sys.stdout),
        RotatingFileHandler(log_file, maxBytes=512_000, backupCount=3, encoding="utf-8"),
    ]
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        handlers=handlers,
    )


def make_bot() -> Bot:
    if TELEGRAM_PROXY:
        session = AiohttpSession(proxy=TELEGRAM_PROXY)
        logging.getLogger("bot").info("Telegram proxy: %s", TELEGRAM_PROXY)
        return Bot(token=BOT_TOKEN, session=session)
    return Bot(token=BOT_TOKEN)


contexts = ContextManager(system_prompt=SYSTEM_PROMPT)
llm = LlmApiClient()
dp = Dispatcher()


@dp.message(Command("start", "help"))
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Привет! Я учебный бот с памятью контекста.\n"
        "Пишите сообщения — я отвечу с учётом диалога.\n"
        "/reset — очистить контекст."
    )


@dp.message(Command("reset"))
async def cmd_reset(message: Message) -> None:
    uid = message.from_user.id if message.from_user else 0
    contexts.clear(uid)
    await message.answer("Контекст очищен. Начнём сначала.")


@dp.message(F.text)
async def on_text(message: Message) -> None:
    if not message.from_user or not message.text:
        return
    uid = message.from_user.id
    user_text = message.text.strip()
    if not user_text:
        return

    contexts.append_user(uid, user_text)
    try:
        result = llm.chat(contexts.messages_for(uid))
    except RuntimeError as exc:
        contexts.rollback_last_user(uid)
        logging.getLogger("bot").exception("Не удалось получить ответ LLM")
        await message.answer(f"Не удалось получить ответ: {exc}")
        return

    contexts.append_assistant(uid, result.text)
    await message.answer(result.text)
    await message.answer(f"Токены: {result.total_tokens}, модель: {result.model}")


@dp.errors()
async def on_error(event: ErrorEvent) -> None:
    logging.getLogger("bot").exception("aiogram error: %s", event.exception)


async def main() -> None:
    setup_logging()
    check_config()
    bot = make_bot()
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Помощь"),
            BotCommand(command="reset", description="Очистить контекст"),
        ]
    )
    logging.getLogger("bot").info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
"""Параметры бота и LLM из .env."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _get(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


BOT_TOKEN = _get("BOT_TOKEN")
OPENAI_API_KEY = _get("OPENAI_API_KEY")
GENAPI_KEY = _get("GENAPI_KEY")
OPENAI_BASE_URL = _get("OPENAI_BASE_URL", "https://api.proxyapi.ru/v1")
OPENAI_MODEL = _get("OPENAI_MODEL", "gpt-4o-mini")
TEMPERATURE = float(_get("TEMPERATURE", "0.7") or "0.7")
MAX_TOKENS = int(_get("MAX_TOKENS", "512") or "512")
REQUEST_TIMEOUT = float(_get("REQUEST_TIMEOUT", "90") or "90")
SYSTEM_PROMPT = _get(
    "SYSTEM_PROMPT",
    "Ты дружелюбный учебный ассистент. Отвечай кратко на русском, помни контекст диалога.",
)
LOG_PATH = _get("LOG_PATH", "bot.log")


def _normalize_telegram_proxy(raw: str | None) -> str | None:
    url = (raw or "").strip()
    if not url:
        return None
    if url.startswith("socks5h://"):
        return "socks5://" + url[len("socks5h://") :]
    return url


TELEGRAM_PROXY = _normalize_telegram_proxy(os.getenv("TELEGRAM_PROXY"))


def llm_api_key() -> str:
    return OPENAI_API_KEY or GENAPI_KEY


def check_config() -> None:
    if not BOT_TOKEN:
        raise SystemExit("Задайте BOT_TOKEN в .env (отдельный бот у @BotFather).")
    if not llm_api_key():
        raise SystemExit("Задайте OPENAI_API_KEY или GENAPI_KEY в .env.")
"""Загрузка настроек из .env."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _get(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


OPENAI_API_KEY = _get("OPENAI_API_KEY")
OPENAI_BASE_URL = _get("OPENAI_BASE_URL", "https://api.proxyapi.ru/v1")
ANTHROPIC_API_KEY = _get("ANTHROPIC_API_KEY") or OPENAI_API_KEY
ANTHROPIC_BASE_URL = _get("ANTHROPIC_BASE_URL", "https://api.proxyapi.ru")
OPENAI_MODEL = _get("OPENAI_MODEL", "gpt-4o-mini")
ANTHROPIC_MODEL = _get("ANTHROPIC_MODEL", "claude-sonnet-4-5-20250929")
REQUEST_TIMEOUT = float(_get("REQUEST_TIMEOUT", "90") or "90")
THINKING_BUDGET = int(_get("THINKING_BUDGET_TOKENS", "1500") or "1500")

SYSTEM_PROMPT = "Вы полезный ассистент, отвечайте на русском языке."


def check_openai() -> None:
    if not OPENAI_API_KEY:
        raise SystemExit("Задайте OPENAI_API_KEY в .env")


def check_anthropic() -> None:
    if not ANTHROPIC_API_KEY:
        raise SystemExit("Задайте ANTHROPIC_API_KEY (или OPENAI_API_KEY) в .env")
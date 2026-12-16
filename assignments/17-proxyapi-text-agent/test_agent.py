"""Думающая модель Claude (Anthropic Messages + reasoning) через ProxyAPI."""

from __future__ import annotations

import logging
from typing import Any

import anthropic

from config import (
    ANTHROPIC_API_KEY,
    ANTHROPIC_BASE_URL,
    ANTHROPIC_MODEL,
    REQUEST_TIMEOUT,
    SYSTEM_PROMPT,
    THINKING_BUDGET,
)

logger = logging.getLogger(__name__)


class ThinkingAgentError(Exception):
    """Ошибка запроса к Claude."""


def create_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(
        api_key=ANTHROPIC_API_KEY,
        base_url=ANTHROPIC_BASE_URL,
        timeout=REQUEST_TIMEOUT,
    )


def _anthropic_messages(history: list[dict[str, str]]) -> list[dict[str, str]]:
    """История без system — только user/assistant для Messages API."""
    out: list[dict[str, str]] = []
    for msg in history:
        if msg["role"] in ("user", "assistant"):
            out.append({"role": msg["role"], "content": msg["content"]})
    return out


def format_message_blocks(message: anthropic.types.Message) -> str:
    lines: list[str] = []
    for block in message.content:
        if getattr(block, "type", None) == "thinking":
            lines.append("——— Размышления ———")
            lines.append(getattr(block, "thinking", str(block)))
        elif getattr(block, "type", None) == "text":
            lines.append("——— Ответ ———")
            lines.append(getattr(block, "text", str(block)))
    usage = message.usage
    if usage:
        lines.append("——— Токены ———")
        lines.append(
            f"вход: {getattr(usage, 'input_tokens', '?')}, "
            f"выход: {getattr(usage, 'output_tokens', '?')}"
        )
        thinking_tok = getattr(usage, "thinking_tokens", None)
        if thinking_tok is not None:
            lines.append(f"размышления: {thinking_tok}")
    return "\n".join(lines)


def generate_thinking_response(
    client: anthropic.Anthropic,
    history: list[dict[str, str]],
    user_text: str,
) -> tuple[str, str, Any]:
    """
    Запрос с extended thinking.
    Возвращает (текст для истории, красивый вывод, raw message).
    """
    history.append({"role": "user", "content": user_text})
    try:
        message = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=_anthropic_messages(history),
            thinking={"type": "enabled", "budget_tokens": THINKING_BUDGET},
        )
    except anthropic.APIError as exc:
        history.pop()
        raise ThinkingAgentError(f"API: {exc}") from exc
    except Exception as exc:
        history.pop()
        raise ThinkingAgentError(f"Сеть или таймаут: {exc}") from exc

    reply_text = ""
    for block in message.content:
        if getattr(block, "type", None) == "text":
            reply_text = getattr(block, "text", "")

    if not reply_text:
        reply_text = "(пустой ответ)"

    history.append({"role": "assistant", "content": reply_text})
    pretty = format_message_blocks(message)
    logger.info("Claude ответ получен, модель=%s", ANTHROPIC_MODEL)
    return reply_text, pretty, message
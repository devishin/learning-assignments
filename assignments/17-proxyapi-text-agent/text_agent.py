"""Консольный ассистент: OpenAI Chat Completions и Claude thinking (ProxyAPI)."""

from __future__ import annotations

import logging
import sys

from openai import APIError, APITimeoutError, OpenAI

from config import (
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    OPENAI_MODEL,
    REQUEST_TIMEOUT,
    SYSTEM_PROMPT,
    check_anthropic,
    check_openai,
)
from test_agent import ThinkingAgentError, create_client, generate_thinking_response

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("text_agent")


class OpenAIChatAgent:
    """Обычная модель: Chat Completions, контекст в списке history."""

    def __init__(self) -> None:
        check_openai()
        self.client = OpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL,
            timeout=REQUEST_TIMEOUT,
        )
        self.history: list[dict[str, str]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
        ]
        logger.info("Режим OpenAI: base_url=%s, model=%s", OPENAI_BASE_URL, OPENAI_MODEL)

    def generate_response(self, user_text: str) -> str:
        self.history.append({"role": "user", "content": user_text})
        try:
            completion = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=self.history,
            )
        except APITimeoutError as exc:
            self.history.pop()
            raise RuntimeError("Таймаут запроса к API") from exc
        except APIError as exc:
            self.history.pop()
            raise RuntimeError(f"Ошибка API: {exc}") from exc

        reply = completion.choices[0].message.content or ""
        self.history.append({"role": "assistant", "content": reply})
        return reply


class ThinkingConsoleAgent:
    """Думающая Claude через test_agent."""

    def __init__(self) -> None:
        check_anthropic()
        self.client = create_client()
        self.history: list[dict[str, str]] = []
        from config import ANTHROPIC_BASE_URL, ANTHROPIC_MODEL

        logger.info(
            "Режим Claude thinking: base_url=%s, model=%s",
            ANTHROPIC_BASE_URL,
            ANTHROPIC_MODEL,
        )

    def generate_response(self, user_text: str) -> str:
        _reply, pretty, _raw = generate_thinking_response(
            self.client, self.history, user_text
        )
        print(pretty)
        return _reply


def print_history(history: list[dict[str, str]]) -> None:
    print("\n=== История диалога ===")
    for msg in history:
        role = msg.get("role", "?")
        if role == "system":
            continue
        print(f"{role}: {msg.get('content', '')[:500]}")
    print("=======================\n")


def choose_mode() -> str:
    print("Выберите режим:")
    print("  1 — обычная модель (OpenAI Chat Completions)")
    print("  2 — думающая Claude (по умолчанию)")
    raw = input("Режим [2]: ").strip()
    return "openai" if raw == "1" else "thinking"


def run_console() -> None:
    mode = choose_mode()
    if mode == "openai":
        agent: OpenAIChatAgent | ThinkingConsoleAgent = OpenAIChatAgent()
    else:
        agent = ThinkingConsoleAgent()

    print('Диалог начат. Команда выхода: "exit"\n')
    while True:
        try:
            user_text = input("Вы: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user_text:
            continue
        if user_text.lower() in ("exit", "quit", "выход"):
            break
        try:
            if mode == "openai":
                answer = agent.generate_response(user_text)
                print(answer)
            else:
                agent.generate_response(user_text)
        except (RuntimeError, ThinkingAgentError) as exc:
            print(f"⚠️ {exc}")

    print_history(agent.history)


if __name__ == "__main__":
    run_console()
    sys.exit(0)
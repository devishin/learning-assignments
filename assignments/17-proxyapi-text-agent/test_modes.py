"""Проверка обоих режимов (короткий запрос, без интерактива)."""

from __future__ import annotations

import sys

from config import check_anthropic, check_openai
from test_agent import ThinkingAgentError, create_client, generate_thinking_response
from text_agent import OpenAIChatAgent


def test_openai() -> None:
    check_openai()
    agent = OpenAIChatAgent()
    reply = agent.generate_response("Ответь одним словом: привет")
    assert reply.strip(), "пустой ответ OpenAI"
    print("OK OpenAI:", reply[:80].replace("\n", " "))


def test_thinking() -> None:
    check_anthropic()
    client = create_client()
    history: list[dict[str, str]] = []
    text, pretty, _ = generate_thinking_response(client, history, "Привет! Ответь кратко.")
    assert text.strip(), "пустой ответ Claude"
    assert "Ответ" in pretty or text in pretty
    print("OK Claude thinking:", text[:80].replace("\n", " "))
    print(pretty[:400], "..." if len(pretty) > 400 else "")


if __name__ == "__main__":
    try:
        test_openai()
        test_thinking()
    except Exception as exc:
        print("FAIL:", exc)
        sys.exit(1)
    print("Все режимы OK")
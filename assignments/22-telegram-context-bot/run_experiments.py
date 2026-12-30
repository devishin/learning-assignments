"""Прогоны для таблицы в README (без Telegram)."""

from __future__ import annotations

import logging

from api_client import LlmApiClient
from config import SYSTEM_PROMPT, check_config

PROMPT = (
    "Придумай слоган для кофейни в 12–15 словах. "
    "Упомяни утро и друзей."
)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    check_config()
    client = LlmApiClient()
    rows: list[tuple] = []
    scenarios = [
        ("gpt-4o-mini", 0.2, 80, 1),
        ("gpt-4o-mini", 0.9, 200, 2),
        ("gpt-4o-mini", 0.7, 512, 3),
    ]
    for model, temp, max_tok, run_no in scenarios:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": PROMPT},
        ]
        r = client.chat(messages, model=model, temperature=temp, max_tokens=max_tok)
        effect = (
            "сжато, предсказуемо"
            if temp <= 0.3
            else ("креативно, разнообразно" if temp >= 0.85 else "баланс длины и креатива")
        )
        # ориентировочно gpt-4o-mini ~ $0.15 / 1M in, $0.60 / 1M out (ProxyAPI близко)
        cost_usd = (r.prompt_tokens * 0.15 + r.completion_tokens * 0.60) / 1_000_000
        rows.append((model, temp, max_tok, run_no, effect, r.total_tokens, cost_usd, r.text[:80]))

    print("\n| Модель | temperature | max_tokens | № | Эффект | total tokens | ~$ |")
    print("|--------|-------------|------------|---|--------|--------------|-----|")
    for model, temp, max_tok, run_no, effect, total, cost, _ in rows:
        print(f"| {model} | {temp} | {max_tok} | {run_no} | {effect} | {total} | {cost:.6f} |")


if __name__ == "__main__":
    main()
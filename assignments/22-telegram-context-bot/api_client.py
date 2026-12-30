"""Клиент OpenAI-совместимого API (ProxyAPI) с логированием."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from openai import APIError, APITimeoutError, OpenAI

from config import (
    MAX_TOKENS,
    OPENAI_BASE_URL,
    OPENAI_MODEL,
    REQUEST_TIMEOUT,
    TEMPERATURE,
    llm_api_key,
)

logger = logging.getLogger("api_client")


@dataclass
class ChatResult:
    text: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    model: str


class LlmApiClient:
    def __init__(self) -> None:
        self.client = OpenAI(
            api_key=llm_api_key(),
            base_url=OPENAI_BASE_URL,
            timeout=REQUEST_TIMEOUT,
        )
        self.default_model = OPENAI_MODEL
        self.default_temperature = TEMPERATURE
        self.default_max_tokens = MAX_TOKENS
        logger.info(
            "LLM client: base_url=%s model=%s temperature=%s max_tokens=%s",
            OPENAI_BASE_URL,
            self.default_model,
            self.default_temperature,
            self.default_max_tokens,
        )

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> ChatResult:
        model = model or self.default_model
        temperature = self.default_temperature if temperature is None else temperature
        max_tokens = self.default_max_tokens if max_tokens is None else max_tokens

        logger.info(
            "Запрос API: model=%s temperature=%s max_tokens=%s messages=%s",
            model,
            temperature,
            max_tokens,
            len(messages),
        )
        for i, msg in enumerate(messages):
            role = msg.get("role", "?")
            preview = (msg.get("content") or "")[:120].replace("\n", " ")
            logger.debug("  msg[%s] role=%s preview=%r", i, role, preview)

        try:
            completion = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except APITimeoutError as exc:
            logger.exception("Таймаут API")
            raise RuntimeError("Таймаут запроса к LLM") from exc
        except APIError as exc:
            logger.exception("Ошибка API: %s", exc)
            raise RuntimeError(f"Ошибка LLM API: {exc}") from exc

        choice = completion.choices[0].message
        text = choice.content or ""
        usage = completion.usage
        pt = int(usage.prompt_tokens or 0) if usage else 0
        ct = int(usage.completion_tokens or 0) if usage else 0
        tt = int(usage.total_tokens or pt + ct) if usage else pt + ct
        used_model = completion.model or model

        logger.info(
            "Ответ API: model=%s prompt_tokens=%s completion_tokens=%s total=%s len=%s",
            used_model,
            pt,
            ct,
            tt,
            len(text),
        )
        return ChatResult(
            text=text,
            prompt_tokens=pt,
            completion_tokens=ct,
            total_tokens=tt,
            model=used_model,
        )
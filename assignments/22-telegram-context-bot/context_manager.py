"""Хранение диалогового контекста в памяти (на пользователя Telegram)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ContextManager:
    """Сообщения OpenAI Chat Completions: system + пары user/assistant."""

    system_prompt: str
    _by_user: dict[int, list[dict[str, str]]] = field(default_factory=dict)

    def _thread(self, user_id: int) -> list[dict[str, str]]:
        if user_id not in self._by_user:
            self._by_user[user_id] = [{"role": "system", "content": self.system_prompt}]
        return self._by_user[user_id]

    def messages_for(self, user_id: int) -> list[dict[str, str]]:
        return list(self._thread(user_id))

    def append_user(self, user_id: int, text: str) -> None:
        self._thread(user_id).append({"role": "user", "content": text})

    def append_assistant(self, user_id: int, text: str) -> None:
        self._thread(user_id).append({"role": "assistant", "content": text})

    def rollback_last_user(self, user_id: int) -> None:
        thread = self._thread(user_id)
        if thread and thread[-1].get("role") == "user":
            thread.pop()

    def clear(self, user_id: int) -> None:
        self._by_user[user_id] = [{"role": "system", "content": self.system_prompt}]

    def clear_all(self) -> None:
        self._by_user.clear()
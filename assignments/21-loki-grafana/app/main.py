"""Тестовое приложение: периодическая отправка логов в Loki."""

from __future__ import annotations

import json
import os
import random
import time
import urllib.error
import urllib.request

LOKI_URL = os.environ.get("LOKI_URL", "http://localhost:3100").rstrip("/")
APP_NAME = os.environ.get("APP_NAME", "my_app")
LEVELS = ("info", "warning", "error", "debug")


def send_log_to_loki(message: str, level: str = "info", app: str | None = None) -> None:
    """POST /loki/api/v1/push — формат streams/values (nanosecond timestamp)."""
    app = app or APP_NAME
    ts = str(int(time.time() * 1_000_000_000))
    payload = {
        "streams": [
            {
                "stream": {"app": app, "level": level},
                "values": [[ts, message]],
            }
        ]
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{LOKI_URL}/loki/api/v1/push",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Loki push failed {exc.code}: {body}") from exc


def main() -> None:
    print(f"Log generator -> {LOKI_URL} app={APP_NAME}", flush=True)
    i = 0
    while True:
        i += 1
        level = random.choice(LEVELS)
        msg = f"events emitted={i} status={'ok' if level != 'error' else 'fail'}"
        send_log_to_loki(msg, level=level)
        print(f"pushed level={level} {msg}", flush=True)
        time.sleep(5)


if __name__ == "__main__":
    main()
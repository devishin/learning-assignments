# Задание 21 — Loki + Grafana

Стек: **Loki** (приём логов), **Grafana** (визуализация), **log-generator** (тестовое приложение с `send_log_to_loki`).

## Часть 1 — docker-compose

```bash
docker compose up -d --build
```

- Grafana: `http://<хост>:3000`
- Datasource Loki провижинится как `http://loki:3100` (внутри сети compose).
- Loki с хоста только через `127.0.0.1:3100` (наружу не публикуется).

## Часть 2 — дашборд

Провижинится автоматически: **«Loki homework — my_app»**

- Таблица: `{app="my_app"}`
- Pie: `sum by (level) (count_over_time({app="my_app"}[$__range]))`

## Часть 3 — `send_log_to_loki`

См. [`app/main.py`](app/main.py) — POST на `/loki/api/v1/push`.

Сервис `log-generator` шлёт логи каждые 5 с с метками `app=my_app`, `level=info|warning|error|debug`.

## Локальный запуск

```bash
cp .env.example .env   # задайте GRAFANA_ADMIN_PASSWORD
docker compose up -d --build
```

Логин Grafana: `admin` + пароль из `.env`.

## Деплой на win2 (учебный сервер)

```bash
python scripts/deploy_win2.py
```

Проверка: `http://195.133.76.105:3000` (логин/пароль — в сообщении после деплоя, не коммитить).
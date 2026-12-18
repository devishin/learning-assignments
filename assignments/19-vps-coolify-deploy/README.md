# Задание 19 — VPS, Docker, Coolify, автодеплой (вариант 1)

Учебный стенд на **win3** (Timeweb VPS под ДЗ). На сервере **уже работает** Naive/Caddy-прокси на `:80` и `:443` — его **не трогаем**. Coolify слушает только **`:8000`**.

## Что сделано на сервере (декабрь 2026)

| Компонент | Статус |
|-----------|--------|
| Docker CE | установлен |
| Coolify UI | `http://185.200.196.103:8000` |
| Proxy Coolify | **NONE** (Caddy на 80/443 не затронут) |
| Приложение **homework-flask** | Coolify, `15000→5000`, публичный GitHub |
| GitHub webhook | `push` → Coolify (`learning-assignments`) |
| Автодеплой проверен | пуш `version: 1.2` → `/info` показывает **1.2** |
| Caddy / прокси `:443` | **active** |

Логин Coolify — в локальном файле `coolify-login.local.txt` (не в git).

## Что осталось только вам (скриншоты для чата)

1. **Cursor → Remote SSH** к `root@win3.nika-it.ru` — скриншот подключения.
2. Скриншот Coolify: сервис **homework-flask** в статусе running / successful deploy.
3. Открыть в браузере: http://185.200.196.103:15000/info — должно быть `"version":"1.2"`.

## Проверка прокси после любых действий

На сервере:

```bash
systemctl is-active caddy    # active
curl -s -o /dev/null -w '%{http_code}\n' https://www.google.com/generate_204
```

## Сдача в чат курса

Шаблон: [SUBMISSION.md](SUBMISSION.md)

## Откат после проверки (не запускать до вашего ОК)

```bash
bash scripts/win3_cleanup_homework.sh
```

Скрипт удаляет Coolify, контейнер `homework-flask`, клон в `/opt/homework-flask`, отключает swap ДЗ. **Docker и Caddy не удаляет.**
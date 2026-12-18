# Задание 19 — VPS, Docker, Coolify, автодеплой (вариант 1)

Учебный стенд на **win3** (Timeweb VPS под ДЗ). На сервере **уже работает** Naive/Caddy-прокси на `:80` и `:443` — его **не трогаем**. Coolify слушает только **`:8000`**.

## Что уже сделано на сервере

| Компонент | Статус |
|-----------|--------|
| Docker CE | установлен |
| Coolify UI | `http://185.200.196.103:8000` |
| Демо Flask (вручную) | `http://185.200.196.103:15000` (контейнер `homework-flask`) |
| Caddy / прокси `:443` | **active**, без конфликта с Coolify |

Логин Coolify — в локальном файле `coolify-login.local.txt` (не в git).

## Что доделать вам (урок + скриншоты)

1. **Cursor → Remote SSH** к `root@win3.nika-it.ru` (ключ из урока).
2. Открыть Coolify: `http://185.200.196.103:8000`, войти.
3. **Servers → Proxy → Custom (None)** — не запускать встроенный прокси Coolify на 80/443 (иначе сломается существующий Caddy).
4. Подключить **GitHub** (Deploy key / OAuth), репозиторий:
   - https://github.com/devishin/learning-assignments  
   - **Base directory:** `assignments/18-flask-docker`  
   - Build pack: **Dockerfile**, порт контейнера **5000**  
   - Публикация: **порт 15000 → 5000** (или другой свободный, не 80/443).
5. Включить **Automatic Deployment** + webhook в GitHub.
6. Тестовый коммит в `app.py` (поле `version` в `/info`) → redeploy → проверка `http://IP:15000/info`.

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
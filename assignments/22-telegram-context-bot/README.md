# Задание 22 — Telegram-бот с контекстом (aiogram + ProxyAPI)

Отдельный проект от ботов «задачи» (06) и «финансы» (16). Тот же **личный чат в Telegram** можно использовать — достаточно открыть диалог с этим ботом.

## Стек

- **aiogram 3** — Telegram
- **openai** SDK — Chat Completions через [ProxyAPI](https://proxyapi.ru) (`OPENAI_BASE_URL=https://api.proxyapi.ru/v1`)
- **context_manager** — контекст в оперативной памяти (на `user_id`)

## Файлы

| Файл | Назначение |
|------|------------|
| `bot.py` | хендлеры, `/reset`, polling |
| `config.py` | `.env`, прокси Telegram |
| `context_manager.py` | история сообщений в RAM |
| `api_client.py` | запросы к LLM + логи параметров и usage |
| `run_experiments.py` | прогоны для таблицы ниже (без Telegram) |

## Установка и запуск

```powershell
cd assignments/22-telegram-context-bot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

В `.env`:

- `BOT_TOKEN` — **отдельный** бот у [@BotFather](https://t.me/BotFather) (чтобы не смешивать с другими заданиями и не дублировать polling).
- `OPENAI_API_KEY` или `GENAPI_KEY` — ключ ProxyAPI (как в задании 17).
- `TELEGRAM_PROXY` — при необходимости до `api.telegram.org` (например `socks5h://127.0.0.1:10808`).

```powershell
python bot.py
```

Команды: обычные сообщения, `/reset` или фраза «очистить контекст» через `/reset`, `/start` — справка.

Логи: консоль + `bot.log` (ошибки, `model` / `temperature` / `max_tokens` / число сообщений, токены ответа).

## Отчёт: влияние параметров модели

Один и тот же промпт: *«Придумай слоган для кофейни…»* (`run_experiments.py`).

| Модель | temperature | max_tokens | № прогона | Эффект | total tokens | Ориентир стоимости |
|--------|-------------|------------|-----------|--------|--------------|-------------------|
| gpt-4o-mini | 0.2 | 80 | 1 | сжато, предсказуемо | 89 | ~$0.000024 |
| gpt-4o-mini | 0.9 | 200 | 2 | креативно, разнообразно | 90 | ~$0.000024 |
| gpt-4o-mini | 0.7 | 512 | 3 | баланс длины и креатива | 93 | ~$0.000026 |

*Стоимость оценена по публичным тарифам ~$0.15/1M input и ~$0.60/1M output для mini-класса; точная сумма — в кабинете ProxyAPI.*

### Usage / ID запросов

- Личный кабинет ProxyAPI → раздел **Статистика / История запросов** (идентификаторы и списание по дате прогона).
- В логах бота строки вида: `Ответ API: model=… prompt_tokens=… completion_tokens=…`.
- Скрин Usage: приложите к репозиторию файл `docs/proxyapi-usage.png` (в репозиторий не добавлен — добавьте при сдаче).

## Проверка контекста

1. Напишите: «Меня зовут Алексей».
2. Спросите: «Как меня зовут?» — бот должен вспомнить.
3. `/reset` и повторите вопрос — бот не помнит имя.

## Сдача

Ссылка на каталог в репозитории:

https://github.com/devishin/learning-assignments/tree/main/assignments/22-telegram-context-bot
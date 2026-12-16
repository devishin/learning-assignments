# ProxyAPI — консольный text agent

Урок: промпт-диктейт через **ProxyAPI** (`api.proxyapi.ru`).

## Файлы

| Файл | Назначение |
|------|------------|
| `text_agent.py` | Класс OpenAI Chat + консоль, выбор режима |
| `test_agent.py` | Claude Messages + **reasoning** (thinking) |
| `test_modes.py` | Автопроверка обоих режимов |
| `config.py` | `.env` |

## Установка

```powershell
cd assignments/17-proxyapi-text-agent
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

В `.env`: ключи ProxyAPI (`OPENAI_API_KEY`, при необходимости `ANTHROPIC_API_KEY`).

## Запуск

```powershell
python text_agent.py
python test_modes.py
```

Режим **2** (по умолчанию) — Claude с блоком размышлений и токенами. Режим **1** — Chat Completions. Выход: `exit` (показ истории).
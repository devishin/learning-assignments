# Сдача — задание 21 (Loki + Grafana)

## Репозиторий

https://github.com/devishin/learning-assignments/tree/main/assignments/21-loki-grafana

## Проверка (win2)

1. Откройте Grafana: **http://195.133.76.105:3000**
2. Логин: `admin` (пароль — в личном сообщении преподавателю / в README деплоя).
3. **Explore** или дашборд **«Loki homework — my_app»**:
   - есть метки `app`, `level`;
   - таблица логов и pie по `level`.
4. Источник данных **Loki** → URL `http://loki:3100`.

## Код

Функция `send_log_to_loki`: `app/main.py`.
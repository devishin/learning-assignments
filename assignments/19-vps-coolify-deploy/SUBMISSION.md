# Шаблон сообщения в чат курса (вариант 1)

Скопируйте и подставьте свои скриншоты.

---

**Вариант:** 1 (повтор за экспертом)

**Провайдер и VPS:** Reg.ru (учебная аренда), Ubuntu 24.04 LTS *(стенд: Timeweb, фактически 22.04)*, 1 vCPU, 1 GB RAM, 20 GB SSD

**IP сервера:** `185.200.196.xxx`

**Репозиторий приложения:** https://github.com/devishin/learning-assignments/tree/main/assignments/18-flask-docker

**Стек:** Docker, Coolify на порту 8000 (без захвата 80/443 — на сервере уже был reverse proxy), Flask, автодеплой через webhook GitHub.

**Проверка автодеплоя:**
- После настройки Coolify: `/info` → `"version":"1.1"`
- После webhook-пуша: `/info` → `"version":"1.2"`, `"deploy_check":"coolify-autodeploy"`
- URL: http://185.200.196.xxx:15000/info

**Скриншоты:**
1. Cursor, Remote SSH к серверу
2. Coolify — работающий сервис (зелёный deploy)

**Сложности:**
- На 80/443 уже был Caddy (прокси); для Coolify выбрал режим **Custom proxy (None)** и вынес приложение на порт **15000**.
- Мало RAM — добавил swap 2 GB перед установкой Coolify.
- Предупреждение установщика о диске (30 GB рекомендовано) — установка прошла успешно.

---
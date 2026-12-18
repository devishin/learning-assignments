# Flask + Docker (задание 18)

Небольшое веб-приложение на Flask в контейнере: образ, запуск и (опционально) Docker Compose.

## Эндпоинты

| Путь | Описание |
|------|----------|
| `GET /` | Приветствие и список маршрутов |
| `GET /info` | Информация о приложении |
| `GET /calc/<a>/<b>` | Сложение и разность двух целых чисел |

Пример: [http://localhost:5000/calc/12/30](http://localhost:5000/calc/12/30)

## Сборка и запуск (Docker)

```powershell
cd assignments/18-flask-docker
docker build -t my-flask-app .
docker run -d -p 5000:5000 --name my-flask-app my-flask-app
```

Проверка: [http://localhost:5000](http://localhost:5000)

Остановка:

```powershell
docker stop my-flask-app
docker rm my-flask-app
```

Если порт **5000** занят, смените проброс, например `-p 5001:5000`, и откройте http://localhost:5001.

## Docker Compose

```powershell
docker compose up -d --build
docker compose down
```

## Публикация образа в Docker Hub (как на уроке)

```powershell
docker tag my-flask-app <ваш_логин>/my-flask-app:latest
docker push <ваш_логин>/my-flask-app:latest
```

## Локально без Docker

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
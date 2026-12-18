"""Простое Flask-приложение для урока по Docker."""

from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def home():
    return jsonify(
        message="Привет! Flask работает в контейнере.",
        endpoints={
            "home": "/",
            "info": "/info",
            "calc": "/calc/<a>/<b>",
        },
    )


@app.get("/info")
def info():
    return jsonify(
        app="my-flask-app",
        description="Учебное приложение (Flask + Docker)",
        version="1.2",
        deploy_check="coolify-autodeploy",
    )


@app.get("/calc/<int:a>/<int:b>")
def calc(a: int, b: int):
    return jsonify(a=a, b=b, sum=a + b, difference=a - b)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
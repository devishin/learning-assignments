# CI/CD — Flask + GitHub Actions + GHCR (задание 20)

Простой Flask-сервис: сборка Docker-образа в GitHub Actions и публикация в **GitHub Container Registry**.

## Локально

```powershell
cd assignments/20-cicd-flask-ghcr
docker build -t cicd-flask-demo .
docker run --rm -p 5000:5000 cicd-flask-demo
```

## GitHub Actions

Workflow: [`.github/workflows/deploy.yml`](../../.github/workflows/deploy.yml)

- **Триггер:** `push` в `main` (изменения в этой папке или в workflow)
- **Job `build-and-push`:** Docker build → `ghcr.io/<owner>/cicd-flask-demo`
- **Job `deploy-ssh` (⭐):** только если в репозитории задана переменная `ENABLE_SSH_DEPLOY=true` и секреты SSH (см. workflow)

Образ: `ghcr.io/devishin/cicd-flask-demo:latest`

## Сдача

Репозиторий: https://github.com/devishin/learning-assignments  
Скрин вкладки **Actions** с успешным run workflow **Build and push to GHCR**.
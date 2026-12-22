FROM python:3.11-slim

# Установка uv
COPY --from=ghcr.io/astral-sh/uv:0.13.11 /uv /bin/uv

# Добавляем виртуальное окружение в PATH, чтобы не писать "uv run" при запуске, так сразу оставляем путь на венв проекта
ENV PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Установка зависимостей под root

COPY pyproject.toml .
COPY uv.lock .
# Создание виртуального окружения через uv sync, --frozen - не трогаем файлы, --no-dev - не ставим дев зависимости и облегчаем образ
# В целом просто кэшируем слой, чтобы он переиспользовался, пока не поменяются зависимости
RUN uv sync --frozen --no-dev

# Копируем код и модель: все что лежит в папке app в папку app в контейнере, все из artifacts кладет в папку artifacts, так приложение и
# артифакты будут в разных файлах и зависимости падать не будут
COPY app/ ./app/
COPY artifacts/ ./artifacts

# https://www.docker.com/blog/understanding-the-docker-user-instruction/ взято отсюда, не задаем uid тк в рамках этого докерфайла
# поскольку он автоматически задается в команде useradd. Далее переключаемся на созданного пользователя
RUN useradd -ms /bin/bash someuser
USER someuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
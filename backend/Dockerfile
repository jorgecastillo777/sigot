# Imagen de la API de SIGOT (Django REST + Gunicorn).
#   docker build -t sigot-api ./backend                 -> imagen de producción (GHCR y Render)
#   docker build --target dev -t sigot-api:dev ./backend -> imagen de desarrollo (pytest y ruff)

# ---------- base: dependencias de producción ----------
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install -r requirements.txt

# ---------- dev: + pytest, pytest-cov y ruff (docker compose) ----------
FROM base AS dev
COPY requirements-ci.txt .
RUN pip install -r requirements-ci.txt
COPY . .
RUN sed -i 's/\r$//' docker/entrypoint.sh && chmod +x docker/entrypoint.sh
ENV DEBUG=True
EXPOSE 8000
ENTRYPOINT ["sh", "docker/entrypoint.sh"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

# ---------- prod: imagen final que se publica en GHCR ----------
FROM base AS prod
COPY . .
RUN sed -i 's/\r$//' docker/entrypoint.sh && chmod +x docker/entrypoint.sh \
    && DEBUG=False SECRET_KEY=solo-para-collectstatic DATABASE_URL=postgres://x:x@localhost:5432/x \
       python manage.py collectstatic --no-input \
    && useradd --create-home --uid 1000 sigot \
    && mkdir -p media && chown -R sigot:sigot /app
USER sigot
ENV DEBUG=False \
    PORT=8000
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD curl -fsS "http://localhost:${PORT}/api/health/" || exit 1
ENTRYPOINT ["sh", "docker/entrypoint.sh"]
CMD ["sh", "-c", "gunicorn core.wsgi:application --bind 0.0.0.0:${PORT} --workers 2 --threads 2 --timeout 120"]

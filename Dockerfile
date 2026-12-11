FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /srv

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/

# No ejecutar como root
RUN useradd --create-home --uid 1000 appuser
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=4)" || exit 1

# Crea las tablas, carga datos de ejemplo si está vacía y arranca gunicorn
CMD ["sh", "-c", "flask --app app init-db && flask --app app seed && exec gunicorn --bind 0.0.0.0:8000 --workers 2 --access-logfile - 'app:create_app()'"]

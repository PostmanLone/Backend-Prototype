# FastAPI demo server for public deployment
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Render/Heroku-style: bind to PORT env when present
ENV PORT=8080

# Gunicorn is optional here; for simplicity run uvicorn directly
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT}

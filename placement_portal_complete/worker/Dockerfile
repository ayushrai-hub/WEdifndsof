FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY backend /app/backend
COPY worker /app/worker

ENV PYTHONPATH=/app/backend

CMD ["bash", "-lc", "celery -A worker.celery_app worker --loglevel=INFO"]


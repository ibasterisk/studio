FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY audio_engine.py test_audio_engine.py .
COPY test_api.py .
COPY studio.html .
COPY static/favicon.png ./static/favicon.png

USER 10001:10001

EXPOSE 8000

CMD ["waitress-serve", "--listen=0.0.0.0:8000", "--threads=4", "--connection-limit=12", "--channel-timeout=60", "--max-request-body-size=104857600", "app:app"]

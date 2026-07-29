# ==========================================
# Stage 1: React Frontend Derleme
# ==========================================
FROM node:20-alpine AS frontend-builder
WORKDIR /web
COPY web/package*.json ./
RUN npm ci
COPY web/ ./
RUN npm run build

# ==========================================
# Stage 2: FastAPI Backend & Single-Port Runtime
# ==========================================
FROM python:3.11-slim AS backend

WORKDIR /app

# Sistem bağımlılıkları (psycopg2 / curl / build araçları)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt-get/lists/*

# Python gereksinimlerini kopyala ve kur
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Uygulama kodlarını, veri dosyalarını ve migration'ları kopyala
COPY app/ ./app/
COPY data/ ./data/
COPY alembic.ini ./
COPY migrations/ ./migrations/

# Stage 1'den derlenen React ön yüz statik dosyalarını web/dist klasörüne kopyala
COPY --from=frontend-builder /web/dist ./web/dist

# Port ve başlangıç komutu
EXPOSE 8000

ENV PYTHONPATH=/app

# Şema migration'ı uygulanmadan sunucu açılmaz — taze DB'de tablo eksikliğiyle patlamasın
CMD ["sh", "-c", "alembic upgrade head && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"]

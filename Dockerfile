# Stage 1: Build React + Vite frontend
FROM node:22-alpine AS frontend-builder
WORKDIR /app/project/frontend
COPY project/frontend/package*.json ./
RUN npm ci --no-audit --no-fund --fetch-retries=5 --fetch-retry-mintimeout=2000 --fetch-retry-maxtimeout=15000
COPY project/frontend/ ./
RUN npm run build

# Stage 2: Python FastAPI backend serving API + built frontend
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

COPY project/backend/requirements.txt ./project/backend/requirements.txt
RUN pip install --no-cache-dir -r ./project/backend/requirements.txt

COPY project/backend ./project/backend
COPY --from=frontend-builder /app/project/frontend/dist ./project/frontend/dist

WORKDIR /app/project/backend
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

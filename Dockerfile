# Stage 1: Build React + Vite frontend
FROM node:22-alpine AS frontend-builder
WORKDIR /app/project/frontend
COPY project/frontend/package*.json ./
RUN npm ci
COPY project/frontend/ ./
RUN npm run build

# Stage 2: Python FastAPI backend serving API + built frontend
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

COPY project/backend/requirements.txt ./project/backend/requirements.txt
RUN pip install --no-cache-dir -r ./project/backend/requirements.txt

COPY project/backend ./project/backend
COPY --from=frontend-builder /app/project/frontend/dist ./project/frontend/dist

WORKDIR /app/project/backend
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

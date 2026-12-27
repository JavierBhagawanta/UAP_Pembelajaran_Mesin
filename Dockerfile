FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 TF_CPP_MIN_LOG_LEVEL=2 CUDA_VISIBLE_DEVICES=-1 \
    TF_NUM_INTRAOP_THREADS=1 TF_NUM_INTEROP_THREADS=1 OMP_NUM_THREADS=1
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py core.py validator.py ./
COPY artifacts/ artifacts/
COPY --from=frontend /build/dist frontend/dist
EXPOSE 8000
CMD ["sh", "-c", "exec gunicorn --workers 1 --threads 1 --timeout 240 --bind 0.0.0.0:${PORT:-8000} app:app"]

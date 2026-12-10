# ChemVision AI — Full-Stack Production Container (Render & Docker Compose compatible)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000 \
    WEB_CONCURRENCY=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libgl1 \
    libgomp1 \
    libxrender1 \
    libxext6 \
    fonts-dejavu-core \
    tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY backend/requirements.txt ./backend/requirements.txt

# Install CPU-only PyTorch first so easyocr does not download ~2.5 GB of CUDA GPU libraries
RUN pip install --upgrade pip \
    && pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r ./backend/requirements.txt

# Copy backend, ML modules, docs, and static frontend files
COPY backend ./backend
COPY ml ./ml
COPY docs ./docs
COPY js ./js
COPY *.html theme-polish.css app.css ./

WORKDIR /app/backend
RUN mkdir -p /app/backend/uploads /app/backend/.cache/easyocr /tmp/chemvision_uploads /tmp/chemvision_easyocr

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.getenv(\"PORT\", \"8000\")}/health', timeout=3)" || exit 1

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers ${WEB_CONCURRENCY:-1}"]

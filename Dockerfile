FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# system deps for pdf parsing & tesseract (OCR optional)
RUN apt-get update && apt-get install -y build-essential poppler-utils tesseract-ocr && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml requirements.txt /app/

RUN pip install --upgrade pip
RUN if [ -f requirements.txt ]; then pip install -r requirements.txt; else pip install .; fi

COPY . /app

ENV DATA_DIR=/app/data/documents
ENV CHROMA_PERSIST_DIR=/app/data/chroma_db

EXPOSE 8000
CMD ["uvicorn", "app.server.app:app", "--host", "0.0.0.0", "--port", "8000"]

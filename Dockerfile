FROM python:3.13-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libxcb1 \
    libgl1 \
    libglib2.0-0 \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-rus \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN which chroma || (echo "chroma CLI не найден — проверьте requirements.txt" && exit 1)

EXPOSE 8080

CMD ["uvicorn", "scr.API.main:app", "--host", "0.0.0.0", "--port", "8080"]
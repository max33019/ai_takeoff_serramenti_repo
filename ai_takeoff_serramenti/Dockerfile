# ---------- AI Takeoff Serramenti (all-in-one) ----------
FROM python:3.11-slim

# System deps for pdf2image (poppler) and Tesseract OCR
RUN apt-get update && apt-get install -y --no-install-recommends \
    poppler-utils tesseract-ocr tesseract-ocr-eng \
    build-essential curl git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY src/ /app/src/
COPY sample/ /app/sample/
COPY models/ /app/models/

# Expose Streamlit port
EXPOSE 8501

# Default: run Streamlit review UI
# Override CMD for CLI operations (e.g., detection) if needed
CMD ["streamlit", "run", "src/review_app.py", "--server.port=8501", "--server.address=0.0.0.0"]

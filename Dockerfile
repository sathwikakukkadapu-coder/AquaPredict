# AquaPredict Containerfile
FROM python:3.11-slim

# Install system dependencies required by GDAL / GEOS / Shapely
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgdal-dev \
    libgeos-dev \
    libproj-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install
COPY backend/requirements.txt backend/
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy backend, models, reports, and data
COPY backend/ backend/
COPY models/ models/
COPY reports/ reports/
COPY data/ data/

# Set working directory to backend
WORKDIR /app/backend

ENV PYTHONPATH=/app/backend
ENV PORT=8000

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

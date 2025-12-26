FROM python:3.12-slim

WORKDIR /app

# Install system dependencies for GeoPandas/GDAL and PostgreSQL client
RUN apt-get update && apt-get install -y \
    gdal-bin \
    libgdal-dev \
    libgeos-dev \
    libproj-dev \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Make scripts executable
RUN chmod +x /app/scripts/*.sh

# Default command (can be overridden by entrypoint)
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]

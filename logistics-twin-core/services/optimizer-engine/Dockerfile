FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y gcc libpq-dev && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create a non-root user
RUN useradd -m -u 1000 appuser
USER appuser

COPY . .

# Default command runs the Celery Worker
CMD ["celery", "-A", "src.entrypoints.worker", "worker", "--loglevel=info"]

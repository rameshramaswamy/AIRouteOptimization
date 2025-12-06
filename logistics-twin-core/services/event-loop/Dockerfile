FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y gcc libpq-dev && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create non-root user
RUN useradd -m -u 1000 appuser
USER appuser

COPY . .

# Run the API and the UDP listener concurrently (using a start script or supervisor)
CMD ["sh", "-c", "uvicorn src.main:app --host 0.0.0.0 --port 8002 & python -m src.ingestion.udp_server"]

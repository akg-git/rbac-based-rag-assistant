# --------------------------------------------------------------
# Dockerfile – FastAPI backend for Render
# --------------------------------------------------------------
FROM python:3.13-slim

# System deps (optional but keep minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev && rm -rf /var/lib/apt/lists/*

# Set workdir
WORKDIR /app

# Install python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY . .

# Expose the port Render expects (default 8000)
EXPOSE 8000

# Entry point
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
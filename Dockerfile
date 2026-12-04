# ==============================================================================
# CyberShield AI - Production Docker Container (Enterprise Deployment)
# Multi-Architecture (amd64, arm64) | Non-root User | Fast Health Probe
# ==============================================================================

FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH="/app" \
    PORT=8000

WORKDIR /app

# Install system dependencies (curl for healthcheck, ca-certificates for SSL)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create non-root user for enterprise container security
RUN useradd -m -u 1001 -s /bin/bash cybershield && \
    chown -R cybershield:cybershield /app

USER cybershield

# Expose production port
EXPOSE 8000

# Container Healthcheck (Kubernetes / ECS / Cloud Run compatible)
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Production Entrypoint
CMD ["python", "run_server.py"]


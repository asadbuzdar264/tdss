# Dockerfile for Antigravity Trading System
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data logs backups

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV TZ=UTC

# Expose port for dashboard (optional)
EXPOSE 8501

# Default command (can be overridden)
CMD ["python", "auto_trading.py"]

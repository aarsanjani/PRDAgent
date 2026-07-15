FROM python:3.12-slim

WORKDIR /app

# Install git required for git-based dependencies (e.g. google-cloud-aiplatform)
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt --extra-index-url https://pypi.org/simple

# Copy application source code
COPY . .

# Expose port (Cloud Run sets PORT env var, default 8080)
EXPOSE 8080

# Run uvicorn server
CMD ["sh", "-c", "uvicorn server:app --host 0.0.0.0 --port ${PORT:-8080}"]

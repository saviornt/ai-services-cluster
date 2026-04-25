# === Build stage (installs everything) ===
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# === Runtime stage (production image) ===
FROM python:3.12-slim
WORKDIR /app

# Security hardening: non-root user (best practice)
RUN useradd -m -u 1000 appuser

# Copy installed Python packages + console scripts (uvicorn, etc.)
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy our application code
COPY app/ ./app/

# Fix permissions
RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 3000

# Production uvicorn command (workers=4 is fine for local + small scale)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "3000", "--workers", "4"]
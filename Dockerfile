FROM python:3.13-slim

# Python and uv configuration
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Copy dependency definitions first for better caching
COPY pyproject.toml uv.lock ./
COPY README.md ./
COPY .python-version ./

# Install dependencies without installing the project yet
RUN uv sync --frozen --no-dev --no-install-project

# Copy application source
COPY src ./src

# Copy Alembic configuration and migration scripts
COPY alembic.ini ./
COPY migrations ./migrations

# Install the project
RUN uv sync --frozen --no-dev

# Use the virtual environment
ENV PATH="/app/.venv/bin:$PATH"

# Create non-root user
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app

USER appuser

# Container health check
HEALTHCHECK --interval=30s \
    --timeout=5s \
    --start-period=10s \
    --retries=3 \
    # CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health/live', timeout=3)"]
    CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen(f\"http://127.0.0.1:{os.getenv('PORT', '8000')}/api/v1/health/live\", timeout=3)"]

EXPOSE 8000

# CMD ["uvicorn", "workspace_backend.main:app", "--host", "0.0.0.0", "--port", "8000"] for development only
# This keeps local development on port 8000 while allowing Railway to inject its own port.
CMD ["sh", "-c", "uvicorn workspace_backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

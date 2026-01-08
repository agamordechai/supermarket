FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install uv

# Copy shared module
COPY shared /app/shared

# Copy service files
COPY analytics-service/pyproject.toml .
COPY analytics-service/app/ ./app/

# Install dependencies from pyproject.toml
RUN uv pip install --system fastapi uvicorn[standard] sqlalchemy psycopg2-binary pydantic pydantic-settings python-dotenv

# Set Python path to include shared module
ENV PYTHONPATH=/app

# Expose port
EXPOSE 8002

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]


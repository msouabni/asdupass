FROM python:3.11-slim

WORKDIR /app

# System deps for ortools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
RUN pip install --no-cache-dir \
    "fastapi>=0.115" \
    "uvicorn[standard]>=0.32" \
    "sqlalchemy>=2.0" \
    "pydantic>=2.9" \
    "pydantic-settings>=2.6" \
    "python-multipart>=0.0.12" \
    "pandas>=2.2" \
    "ortools>=9.11" \
    "alembic>=1.13"

COPY app ./app

ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

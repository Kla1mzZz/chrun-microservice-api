FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MLFLOW_TRACKING_URI=http://mlflow:5000 

WORKDIR /app

COPY pyproject.toml ./

RUN pip install --no-cache-dir uv && uv sync

COPY artifacts ./artifacts 
COPY src ./src


EXPOSE 8000

CMD ["uv", "run", "gunicorn", "src.main:app", "-k", "uvicorn.workers.UvicornWorker", "-w", "2", "-b", "0.0.0.0:8000"]
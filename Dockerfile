FROM python:3.12-slim

WORKDIR /code
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

COPY app ./app
COPY data ./data

RUN useradd --create-home appuser
USER appuser

CMD ["sh", "-c", "exec .venv/bin/fastapi run app/main.py --port ${PORT:-8000}"]
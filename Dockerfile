FROM docker.io/astral/uv:python3.12-trixie-slim AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

COPY pyproject.toml uv.lock /app/
COPY apps /app/apps
COPY packages /app/packages

RUN uv sync --frozen --no-editable --no-dev

FROM docker.io/python:3.12-slim-trixie

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY .env /app/.env

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

CMD ["backend-start"]

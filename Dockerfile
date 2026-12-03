# Image Python légère (version "slim")
FROM python:3.12-slim

# On récupère l'outil uv depuis son image officielle
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# 1. D'abord les dépendances seules (cette étape reste en cache tant qu'elles ne changent pas)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# 2. Puis notre code
COPY README.md ./
COPY src ./src
RUN uv sync --frozen --no-dev

ENV PATH="/app/.venv/bin:$PATH"
ENTRYPOINT ["velib"]
CMD ["top"]

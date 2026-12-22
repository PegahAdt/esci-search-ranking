# CPU serving image. Models and indices are mounted at /artifact, not baked in.
FROM docker.io/library/python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/app/.venv PYTHONUNBUFFERED=1
COPY pyproject.toml uv.lock ./
COPY packages/ranking-eval packages/ranking-eval
RUN uv sync --locked --no-dev --no-install-project --no-editable
COPY src src
RUN uv sync --locked --no-dev --no-editable
ENV PATH=/app/.venv/bin:$PATH ESCI_ARTIFACT=/artifact
EXPOSE 8000
USER 1000
# One process: the indices are shared by threads, and the heavy work releases the GIL.
CMD ["uvicorn", "esci_search.serving.app:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--proxy-headers"]

# References:
# https://docs.astral.sh/uv/guides/integration/docker
# https://uvicorn.dev/deployment/docker

# --- Stage 1 ---
FROM python:3.14-slim AS builder
# Copy uv binaries from the uv image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_LINK_MODE=copy
ENV UV_PROJECT_ENVIRONMENT=/app/.venv
ENV UV_PYTHON_DOWNLOADS=0

# Install dependencies
# Cache only uv lockfile changes
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-dev --no-install-project --no-editable

COPY README.md pyproject.toml uv.lock server.py /app/
COPY src /app/src

# Sync the project
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable

# --- Stage 2 ---
FROM python:3.14-slim AS runtime

WORKDIR /app

# Create a non-root user for security
RUN useradd --create-home --uid 10001 --shell /usr/sbin/nologin canvas && chown canvas:canvas /app
ENV FASTMCP_HOME=/home/canvas/.fastmcp
USER canvas
RUN mkdir -p "$FASTMCP_HOME/oauth-proxy"
VOLUME ["/home/canvas/.fastmcp/oauth-proxy"]

# Copy only the pre-built virtual environment from the builder
COPY --from=builder --chown=canvas:canvas /app/.venv /app/.venv

# Copy the source tree used by the web server and API clients.
COPY --from=builder --chown=canvas:canvas /app/src /app/src
COPY --from=builder --chown=canvas:canvas /app/server.py /app/server.py

# Add virtual environment to PATH so 'uvicorn' is accessible
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

# Expose FastAPI's default port
EXPOSE 8000

CMD ["fastmcp", "run", "server.py:mcp", "--transport", "http", "--host", "0.0.0.0", "--port", "8000"]

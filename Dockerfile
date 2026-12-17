# References:
# https://docs.astral.sh/uv/guides/integration/docker
# https://uvicorn.dev/deployment/docker

# --- Stage 1 ---
FROM python:3.14-slim AS builder

# Copy uv binaries from the uv image
COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    UV_PYTHON_DOWNLOADS=0

# Install dependencies only so application changes do not invalidate the venv.
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev --no-install-project

# --- Stage 2 ---
FROM python:3.14-slim AS runtime

WORKDIR /app

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH=/app/src \
    PYTHONUNBUFFERED=1 \
    FASTMCP_HOME=/home/canvas/.fastmcp

# Create a non-root user and writable FastMCP OAuth directory
RUN useradd --create-home --uid 10001 --shell /usr/sbin/nologin canvas \
    && mkdir -p "$FASTMCP_HOME/oauth-proxy" \
    && chown -R canvas:canvas /app "$FASTMCP_HOME"

# Copy only the pre-built dependency environment from the builder
COPY --from=builder --chown=canvas:canvas /app/.venv /app/.venv

# Copy the application source.
COPY --chown=canvas:canvas server.py /app/server.py
COPY --chown=canvas:canvas src /app/src

VOLUME ["/home/canvas/.fastmcp/oauth-proxy"]

USER canvas

EXPOSE 8000

CMD ["fastmcp", "run", "server.py:mcp", "--transport", "http", "--host", "0.0.0.0", "--port", "8000"]

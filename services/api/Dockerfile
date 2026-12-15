# Image for the Pneumoseg API. Build from the repo root:
#   docker build -f services/api/Dockerfile -t pneumoseg-api .
# The base images are multi-arch, so the same file builds for x86 (laptop)
# and ARM (Oracle server): add --platform linux/arm64 to build for ARM.

FROM python:3.12-slim

# uv, copied from its official image at the same version you use locally.
COPY --from=ghcr.io/astral-sh/uv:0.13.12 /uv /bin/uv

WORKDIR /app

# Compile .py to bytecode at build time (faster start), copy files instead of
# linking them, and never install the dev tools (pytest, mypy...) in the image.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1

# 1) Dependencies only. This layer changes only when uv.lock changes, so
#    Docker reuses it from cache when you only edit your own code.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-install-project

# 2) Your code, then install the project itself.
COPY src ./src
RUN uv sync --locked

# Run as an ordinary user, not root: a bug in the app can't take over the container.
RUN useradd --create-home --uid 1000 app
USER app

# The virtual environment's programs (uvicorn, python) come first on the PATH.
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

# Docker asks every 30 s whether the API is alive.
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]

# 0.0.0.0 = accept connections from outside the container, not only from inside it.
CMD ["uvicorn", "pneumoseg.api:app", "--host", "0.0.0.0", "--port", "8000"]

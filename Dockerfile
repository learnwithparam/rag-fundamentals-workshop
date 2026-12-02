FROM python:3.11-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.32 /uv /uvx /bin/

# The packages live outside /workspace, so the folder mounted there cannot hide them.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

WORKDIR /workspace
COPY pyproject.toml uv.lock ./
RUN uv sync --locked

RUN useradd -m -s /bin/bash jupyter && chown -R jupyter:jupyter /workspace /opt/venv
USER jupyter

EXPOSE 8888
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser"]

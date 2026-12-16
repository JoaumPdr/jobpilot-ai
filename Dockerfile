FROM python:3.12.14-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e

COPY --from=ghcr.io/astral-sh/uv:0.12.7@sha256:95f2aa1fe59274951cfe9b0cbc7972e879ff1004bc8945d130a32eb0dbd85945 /uv /bin/uv

WORKDIR /app
ENV UV_PYTHON_DOWNLOADS=never \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-install-project --no-cache

COPY app/ app/
COPY dashboard/ dashboard/
COPY data/ data/
COPY migrations/ migrations/
COPY prompts/ prompts/
COPY alembic.ini streamlit_app.py ./
COPY scripts/compose_database.py scripts/

RUN useradd --create-home --user-group --uid 10001 jobpilot
USER jobpilot

EXPOSE 8000 8501
ENTRYPOINT ["uv", "run", "--no-sync"]

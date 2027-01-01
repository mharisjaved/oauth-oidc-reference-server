FROM python:3.13-slim

# Install uv, the same version as in .github/workflows/tests.yml
COPY --from=ghcr.io/astral-sh/uv:0.13.1 /uv /uvx /usr/local/bin/

WORKDIR /app

# Leave the test tools out, also when "uv run" checks the environment at start
ENV UV_NO_DEV=1

# Copy the project file and the lockfile for dependency resolution
COPY pyproject.toml uv.lock ./

# Copy the server
COPY python_oauth_server/ ./python_oauth_server/

# Install all dependencies using the lockfile
RUN uv sync --frozen

# Set working directory to the server
WORKDIR /app/python_oauth_server

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# Image of the telemetry API (D13), built on the server from this repository.
# Python 3.14 as in D16; Debian 13 "trixie", the same system as the database image (D22).
# "slim" has no compilers: every dependency is installed from a ready-made wheel.
FROM python:3.14.11-slim-trixie

# No .pyc files in the image, log lines printed at once (not buffered),
# no pip cache (smaller image) and no check for a newer pip.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Dependencies first, in their own layer: Docker rebuilds it only when
# requirements.lock changes, not after every change in the code.
# requirements.lock pins every package, also the indirect ones (D11),
# so a rebuild during the study installs exactly the same versions.
COPY requirements.lock ./
RUN pip install -r requirements.lock

# The API and the database migrations (applied with "docker compose run --rm migrate").
COPY alembic.ini ./
COPY migrations ./migrations
COPY telemetry_pipeline ./telemetry_pipeline

# Run as an ordinary user, not as root: a bug in the API does not give
# administrator rights inside the container.
RUN useradd --system --uid 10001 --no-create-home api
USER api

EXPOSE 8000

# --no-access-log: by default uvicorn logs every request together with the
# client's IP address; IP addresses of the players are not stored (D5).
CMD ["uvicorn", "telemetry_pipeline.api:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]

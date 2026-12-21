# game-telemetry-pipeline

Data pipeline and analytics system for gameplay telemetry from
[Escape From The Factory](https://github.com/RadoslawG123/EscapeFromTheFactoryGame),
a 2D platformer built in Godot.

> Work in progress - engineering thesis project (AGH University of Krakow).

## Overview

The game sends gameplay events (e.g. player deaths, reached checkpoints) to a REST API.
Events are validated, processed by an ETL pipeline and stored in a database.
A web dashboard presents death heatmaps, drop-off points and the progression funnel.

## Repository structure

```text
telemetry_pipeline/   # Python package: API (ETL later)
tests/                # tests (most without a database, some against a test database)
docs/                 # design decisions log
compose.yaml          # Docker Compose stack (PostgreSQL)
compose.server.yaml   # server only: API, migrations, Traefik (HTTPS)
Dockerfile            # image of the API, built on the server
traefik/              # routing and limits of the reverse proxy
scripts/              # server scripts (database backup)
alembic.ini           # database migrations configuration (Alembic)
migrations/           # database migrations
.env.example          # configuration template, copy to .env
requirements.txt      # runtime dependencies
requirements.lock     # exact versions of all packages in the API image
requirements-dev.txt  # development and test dependencies
```

## Getting started

Requirements: Python 3.14, Docker with Docker Compose (on Windows: Docker Desktop).

Create a virtual environment and install the dependencies:

```bash
# Windows: py -V:3.14 -m venv .venv
python3.14 -m venv .venv

# Windows (PowerShell): .venv\Scripts\Activate.ps1
source .venv/bin/activate

pip install -r requirements-dev.txt
```

Start the database (PostgreSQL in Docker). First create the local configuration
and set `POSTGRES_PASSWORD` in `.env` to a long random value:

```bash
# Windows (PowerShell): Copy-Item .env.example .env
cp .env.example .env

# Generate a password:
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Then start the database and check that it is `healthy`:

```bash
docker compose up -d
docker compose ps
```

Apply the database migrations (creates or updates the tables). Run it after
starting the database and after pulling new migrations:

```bash
alembic upgrade head
alembic current         # shows the migration the database is at
```

The database port is published on `127.0.0.1:5432` only, so it is not reachable
from other machines. Open an SQL shell inside the container
(user and database names as in `.env`):

```bash
docker compose exec db psql -U telemetry_admin -d telemetry
```

Stop the database:

```bash
docker compose down      # keeps the data (volume pgdata)
docker compose down -v   # also DELETES all data in the volume
```

Run the tests. Most tests need no database. The tests of storing events use a
separate test database in the same container, so the database must be running.
Create the test database once (its name is `POSTGRES_DB` from `.env` with `_test`
added); the tests build its tables with the migrations and empty them before each test:

```bash
docker compose exec db createdb -U telemetry_admin telemetry_test   # once
pytest
```

Run the API locally:

```bash
uvicorn telemetry_pipeline.api:app --reload
```

- Health check: http://127.0.0.1:8000/health
- Readiness check (the API can reach the database, needs `.env` and a running database):
  http://127.0.0.1:8000/ready
- Interactive API docs (Swagger UI): http://127.0.0.1:8000/docs

Draw the map of player deaths (positions of `player_died` events over the level
area; needs a running database, the image is saved to `output/death_map.png`):

```bash
python -m telemetry_pipeline.death_map
```

## Backups (server)

`scripts/backup.sh` saves a compressed copy of the whole database to a separate disk
mounted at `/mnt/telemetry-backup` and keeps the copies from the last 7 days. Cron runs it
every night (`crontab -l`, server time is UTC) and writes the result to a log:

```cron
15 3 * * * bash /home/eouser/game-telemetry-pipeline/scripts/backup.sh >> /home/eouser/telemetry-backup.log 2>&1
```

Check that a backup can be restored, using a temporary database (the real one is not touched):

```bash
FILE=$(ls -t /mnt/telemetry-backup/*.dump | head -1)
docker compose exec -T db sh -c 'createdb -U "$POSTGRES_USER" restore_test'
docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d restore_test --exit-on-error' < "$FILE"
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d restore_test -c "SELECT count(*) FROM raw_events"'
docker compose exec -T db sh -c 'dropdb -U "$POSTGRES_USER" restore_test'
```

To restore on a new server, start only the empty database (`docker compose up -d db`),
create the `telemetry_api` role and run `pg_restore` with `-d "$POSTGRES_DB"` instead of
`restore_test`. Do not run the migrations before that: the copy already contains the tables.
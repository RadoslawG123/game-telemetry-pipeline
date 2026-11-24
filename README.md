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
tests/                # unit tests
docs/                 # design decisions log
requirements.txt      # runtime dependencies
requirements-dev.txt  # development and test dependencies
```

## Getting started

Requirements: Python 3.14.

Create a virtual environment and install the dependencies:

```bash
# Windows: py -V:3.14 -m venv .venv
python3.14 -m venv .venv

# Windows (PowerShell): .venv\Scripts\Activate.ps1
source .venv/bin/activate

pip install -r requirements-dev.txt
```

Run the tests:

```bash
pytest
```

Run the API locally:

```bash
uvicorn telemetry_pipeline.api:app --reload
```

- Health check: http://127.0.0.1:8000/health
- Interactive API docs (Swagger UI): http://127.0.0.1:8000/docs

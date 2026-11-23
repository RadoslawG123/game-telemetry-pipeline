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
```

## Getting started

_To be added._
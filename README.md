# Toolforge

Toolforge is a small Python project for experimenting with eval-driven agent workflows. It includes a CLI, deterministic tool integrations, and a simple evaluation harness.

## Features

- CLI commands for health checks, demos, and eval runs
- Deterministic tool-based agent flows
- Local Docker/Postgres setup for development
- Basic eval structure for measuring agent behavior

## Requirements

- Python 3.11+
- Docker Desktop (for the local Postgres setup)

## Quick start

```bash
cd /path/to/toolforge
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
cp .env.example .env
```

Start the local services:

```bash
docker compose up -d
```

Run the CLI:

```bash
toolforge health
toolforge eval --suite week1_regression
toolforge demo
```

## Project layout

- src/toolforge/ - main package
- evals/ - evals and harness code
- docs/ - documentation
- data/ - seed data and local assets

## Notes

This project is intended for local experimentation and learning. If you want to use the optional LLM features, set your OpenAI key in the environment before running the relevant commands.

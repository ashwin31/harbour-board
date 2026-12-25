# Harbour Board

A small web app that says when the next boats leave, and counts its visitors in a database. It is the project of a free course, DevOps and Cloud for Your First Job, and small enough to read in ten minutes. Every push is tested, and every commit on `main` becomes a container image.

## Run it

You need Docker with Compose, on Linux, macOS or WSL.

    cp .env.example .env
    docker compose up -d --build
    ./check.sh

Then open http://localhost:8000. To stop it, `docker compose down`. That keeps the visitor count; `docker compose down -v` deletes it.

## How it works

```mermaid
flowchart LR
  visitor --> web[web: Flask and gunicorn] --> db[(db: PostgreSQL)]
  push --> tests --> image[image on ghcr.io]
```

| Page | What it does |
|---|---|
| `/` | the boats that still leave today; `/?now=10:00` asks for another time |
| `/visits` | counts one visit in the database |
| `/health` | is the program alive? It asks nobody else |
| `/ready` | can it serve visitors? It asks the database |
| `/metrics` | numbers for Prometheus |

| Setting | Meaning |
|---|---|
| `DATABASE_URL` | where the database is |
| `APP_VERSION` | the version that `/` shows, `dev` if it is not set |
| `LOG_LEVEL` | how much the app writes to its log, `INFO` if it is not set |

## Test it

    python3 -m venv .venv
    . .venv/bin/activate
    pip install -r requirements-dev.txt
    python -m pytest

The tests need no database.

The branches whose names begin with `lesson/` are mistakes made on purpose, so that you can read a red run under **Actions**.

## What went wrong, and what changed

PostgreSQL starts twice when its volume is new: once to prepare the database, and once for real. A health check that asked over the local socket said "ready" during the first of the two, too early. It now asks over the network address, which only answers in the real start (`compose.yaml`).

## What is missing

- One worker and one server. If either is busy or stops, visitors wait.
- The password in `.env.example` is for trying the app on your own computer only.
- `/metrics` is open to every visitor. In real use, only the monitoring should reach it.
- The images are built, but nothing puts them on a server by itself.

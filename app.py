"""Harbour Board: says when the next boats leave, and counts its visitors."""
import logging
import os
import time

import psycopg
from flask import Flask, jsonify, request
from prometheus_client import Counter, Histogram, generate_latest

VERSION = os.environ.get("APP_VERSION", "dev")
BOATS = [
    {"time": "09:15", "to": "Stone Island"},
    {"time": "12:00", "to": "North Pier"},
    {"time": "17:40", "to": "Stone Island"},
]
REQUESTS = Counter(
    "board_requests_total", "Requests answered", ["page", "status"]
)
SECONDS = Histogram("board_request_seconds", "Time to answer", ["page"])

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
app = Flask(__name__)


def database():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=2)


def boats_after(now):
    """The boats that leave at this time or later, such as "12:00"."""
    return [boat for boat in BOATS if boat["time"] >= now]


@app.before_request
def start_clock():
    request.started = time.perf_counter()


@app.after_request
def count(response):
    page = request.path if request.url_rule else "other"
    REQUESTS.labels(page, response.status_code).inc()
    SECONDS.labels(page).observe(time.perf_counter() - request.started)
    return response


@app.get("/")
def board():
    now = request.args.get("now", time.strftime("%H:%M"))
    return jsonify(version=VERSION, boats=boats_after(now))


@app.get("/visits")
def visits():
    with database() as db:
        db.execute("CREATE TABLE IF NOT EXISTS visits (at timestamptz)")
        db.execute("INSERT INTO visits VALUES (now())")
        number = db.execute("SELECT count(*) FROM visits").fetchone()[0]
    return jsonify(visits=number)


@app.get("/health")
def health():
    """Is the program alive? It asks nobody else."""
    return "ok\n"


@app.get("/ready")
def ready():
    """Can it serve visitors? It needs its database for that."""
    try:
        with database() as db:
            db.execute("SELECT 1")
    except (KeyError, psycopg.Error) as problem:
        app.logger.warning("not ready: %s", type(problem).__name__)
        return "no database\n", 503
    return "ready\n"


@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": "text/plain; version=0.0.4"}

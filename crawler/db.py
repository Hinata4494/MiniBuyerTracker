from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from crawler import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    tcin TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    price REAL,
    image_url TEXT,
    first_seen_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL,
    new_in_run_id INTEGER REFERENCES crawl_runs(id)
);

CREATE TABLE IF NOT EXISTS crawl_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    products_seen INTEGER,
    new_products_count INTEGER,
    status TEXT NOT NULL DEFAULT 'success'
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def get_connection(db_path: Path = config.DB_PATH):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)


def get_existing_tcins(conn: sqlite3.Connection) -> set[str]:
    rows = conn.execute("SELECT tcin FROM products").fetchall()
    return {row["tcin"] for row in rows}


def start_run(conn: sqlite3.Connection) -> int:
    cur = conn.execute(
        "INSERT INTO crawl_runs (started_at, status) VALUES (?, 'running')",
        (_now(),),
    )
    return cur.lastrowid


def finish_run(conn: sqlite3.Connection, run_id: int, products_seen: int, new_products_count: int, status: str = "success") -> None:
    conn.execute(
        """
        UPDATE crawl_runs
        SET finished_at = ?, products_seen = ?, new_products_count = ?, status = ?
        WHERE id = ?
        """,
        (_now(), products_seen, new_products_count, status, run_id),
    )


def upsert_product(conn: sqlite3.Connection, product, run_id: int, is_new: bool) -> None:
    now = _now()
    if is_new:
        conn.execute(
            """
            INSERT INTO products (tcin, title, url, price, image_url, first_seen_at, last_seen_at, new_in_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (product.tcin, product.title, product.url, product.price, product.image_url, now, now, run_id),
        )
    else:
        conn.execute(
            """
            UPDATE products
            SET title = ?, url = ?, price = ?, image_url = ?, last_seen_at = ?
            WHERE tcin = ?
            """,
            (product.title, product.url, product.price, product.image_url, now, product.tcin),
        )

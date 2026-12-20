import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from .config import BASE_DIR, settings

MIGRATIONS_DIR = BASE_DIR / "backend" / "migrations"


def _resolve_sqlite_path(database_url: str) -> str:
    if database_url.startswith("sqlite:///"):
        raw = database_url[len("sqlite:///"):]
        if raw == ":memory:":
            return ":memory:"
        p = Path(raw)
        if not p.is_absolute():
            p = BASE_DIR / p
        p.parent.mkdir(parents=True, exist_ok=True)
        return str(p)
    raise RuntimeError(
        f"Unsupported DATABASE_URL '{database_url}' in current runtime. "
        "Configure SQLite locally or install psycopg2/SQLAlchemy for PostgreSQL."
    )


def get_connection() -> sqlite3.Connection:
    db_path = _resolve_sqlite_path(settings.DATABASE_URL)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def db_session() -> Iterator[sqlite3.Connection]:
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def run_migrations() -> list[str]:
    applied: list[str] = []
    if not MIGRATIONS_DIR.exists():
        return applied

    sql_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    with db_session() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, applied_at TEXT NOT NULL)"
        )
        existing = {
            row["version"]
            for row in conn.execute("SELECT version FROM schema_migrations").fetchall()
        }
        for sql_file in sql_files:
            version = sql_file.name
            if version in existing:
                continue
            script = sql_file.read_text(encoding="utf-8")
            conn.executescript(script)
            conn.execute(
                "INSERT INTO schema_migrations (version, applied_at) VALUES (?, ?)",
                (version, datetime.now(timezone.utc).isoformat()),
            )
            applied.append(version)
    return applied

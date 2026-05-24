import sqlite3
from pathlib import Path
from app.config.settings import settings

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db(schema_path: str | Path = "schema.sql") -> None:
    schema = Path(schema_path).read_text(encoding="utf-8")
    with get_conn() as conn:
        conn.executescript(schema)
        conn.commit()

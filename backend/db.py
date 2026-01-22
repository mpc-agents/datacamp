from __future__ import annotations

from pathlib import Path
import duckdb

DEFAULT_DB_PATH = Path("data/events.duckdb")
SCHEMA_PATH = Path("backend/sql/schema.sql")


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> duckdb.DuckDBPyConnection:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(db_path))


def init_schema(conn: duckdb.DuckDBPyConnection) -> None:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.execute(schema_sql)

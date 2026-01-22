from __future__ import annotations

import argparse
from pathlib import Path
import duckdb

from backend.db import DEFAULT_DB_PATH, get_connection, init_schema


def ingest_csv(conn: duckdb.DuckDBPyConnection, csv_path: Path) -> int:
    init_schema(conn)
    conn.execute(
        """
        INSERT INTO raw_events
        SELECT
            CAST(event_time AS TIMESTAMP) AS event_time,
            user_id,
            event_name,
            category,
            CAST(amount AS DOUBLE) AS amount
        FROM read_csv_auto(?, header=True);
        """,
        [str(csv_path)],
    )
    row_count = conn.execute("SELECT COUNT(*) FROM raw_events;").fetchone()[0]
    return int(row_count)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest a CSV into DuckDB.")
    parser.add_argument("--csv", default="data/sample.csv", help="Path to CSV file")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="Path to DuckDB file")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    conn = get_connection(args.db)
    try:
        row_count = ingest_csv(conn, csv_path)
    finally:
        conn.close()
    print(f"raw_events row count: {row_count}")


if __name__ == "__main__":
    main()

from __future__ import annotations

import argparse
from pathlib import Path
import duckdb

from backend.db import DEFAULT_DB_PATH, get_connection, init_schema

REQUIRED_COLUMNS = {"event_time", "user_id", "event_name", "category", "amount"}


def ingest_csv(conn: duckdb.DuckDBPyConnection, csv_path: Path) -> int:
    init_schema(conn)
    columns = conn.execute(
        "DESCRIBE SELECT * FROM read_csv_auto(?, header=True);",
        [str(csv_path)],
    ).fetchall()
    column_names = {row[0] for row in columns}
    missing = REQUIRED_COLUMNS - column_names
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    invalid_event_time = conn.execute(
        """
        SELECT COUNT(*)
        FROM read_csv_auto(?, header=True)
        WHERE event_time IS NULL
           OR try_cast(event_time AS TIMESTAMP) IS NULL;
        """,
        [str(csv_path)],
    ).fetchone()[0]
    if invalid_event_time:
        raise ValueError("Invalid event_time values detected in CSV.")

    invalid_amount = conn.execute(
        """
        SELECT COUNT(*)
        FROM read_csv_auto(?, header=True)
        WHERE amount IS NULL
           OR try_cast(amount AS DOUBLE) IS NULL;
        """,
        [str(csv_path)],
    ).fetchone()[0]
    if invalid_amount:
        raise ValueError("Invalid amount values detected in CSV.")

    csv_literal = str(csv_path).replace("'", "''")
    conn.execute(
        f"""
        CREATE OR REPLACE TEMP VIEW staging_events AS
        SELECT
            CAST(event_time AS TIMESTAMP) AS event_time,
            user_id,
            event_name,
            category,
            CAST(amount AS DOUBLE) AS amount
        FROM read_csv_auto('{csv_literal}', header=True);
        """
    )
    conn.execute(
        """
        INSERT INTO raw_events
        SELECT s.event_time, s.user_id, s.event_name, s.category, s.amount
        FROM staging_events s
        WHERE NOT EXISTS (
            SELECT 1
            FROM raw_events r
            WHERE r.event_time = s.event_time
              AND r.user_id = s.user_id
              AND r.event_name = s.event_name
              AND r.category = s.category
              AND r.amount = s.amount
        );
        """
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

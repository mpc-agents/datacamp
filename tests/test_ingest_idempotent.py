from pathlib import Path

from backend.db import get_connection
from backend.ingest import ingest_csv


def test_ingest_idempotent(tmp_path: Path) -> None:
    db_path = tmp_path / "events.duckdb"
    csv_path = Path("data/sample.csv")

    conn = get_connection(db_path)
    try:
        first_count = ingest_csv(conn, csv_path)
        second_count = ingest_csv(conn, csv_path)
    finally:
        conn.close()

    assert first_count == 50
    assert second_count == 50

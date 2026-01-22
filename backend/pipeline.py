from __future__ import annotations

import duckdb


def compute_metrics(conn: duckdb.DuckDBPyConnection) -> dict[str, float]:
    raise NotImplementedError("Metrics pipeline not implemented in scaffold.")

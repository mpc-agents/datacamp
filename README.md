# CSV to DuckDB to Streamlit (MVP Scaffold)

This repository contains the minimal scaffold for a CSV ingestion pipeline into DuckDB and a Streamlit dashboard placeholder.

## Local setup (Python 3.11 + uv)

1) Create and activate a virtual environment
```bash
uv venv
source .venv/bin/activate
```

2) Install dependencies
```bash
uv pip install -e .
```

## Ingest sample CSV and print row count
```bash
python -m backend.ingest --csv data/sample.csv --db data/events.duckdb
```

## Verification
```bash
python -m backend.ingest --csv data/sample.csv --db data/events.duckdb
pytest
```

## Run the Streamlit app
```bash
streamlit run app/app.py
```

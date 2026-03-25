# de-tech-assessment

Simple data engineering challenge solution.

## Pipeline flow
1. Fetch one hour of files from source S3 into the raw data lake.
2. Extract important events from raw files into curated data.
3. Compute distance per vehicle per operating period.
4. Load curated outputs into a SQL-queryable SQLite warehouse.

## Main folders
- `src/ingest`: incremental hourly ingestion
- `src/transform`: event extraction and distance calculations
- `src/warehouse`: SQL DDL and warehouse loading
- `orchestration`: schedule and incremental state
- `sql`: example analytics and checks

## Metadata adherence
The project is aligned to the PDF dictionary:
- raw event envelope: `event`, `on`, `at`, `data`, `organization_id`
- vehicle payload: `data.id`, `data.location.lat`, `data.location.lng`, `data.location.at`
- operating period payload: `data.id`, `data.start`, `data.finish`

## How to run (local)

From the repository root, with Python 3.10+ and AWS credentials that can read `s3://de-tech-assessment-2022`:

```text
pip install -r requirements.txt
python -m src.ingest.fetch_hourly
python -m src.transform.extract_events
python -m src.transform.build_fact_trip_distance
python -m src.warehouse.load_dw
```

Use `orchestration/hourly_pipeline.yaml` as the intended hourly order. Incremental hour is tracked in `orchestration/state/last_processed_hour.json`.

Optional: `pytest tests/`

The assessment asks optionally for containerization for local runs; this repo stays minimal—add a Dockerfile later if you need to satisfy that requirement strictly.

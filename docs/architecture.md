# Architecture

This project uses a simple three-layer flow:

1. **Ingest**: download one hour from source S3 into `data_lake/raw`.
2. **Transform**: create curated event and distance outputs in `data_lake/curated`.
3. **Warehouse**: load curated files into SQLite tables for SQL queries.

Incremental control is managed by `orchestration/state/last_processed_hour.json`.

Input contract is the metadata event dictionary:
- envelope: `event`, `on`, `at`, `data`, `organization_id`
- `on = vehicle`: `data.id`, `data.location.lat`, `data.location.lng`, `data.location.at`
- `on = operating_period`: `data.id`, `data.start`, `data.finish`

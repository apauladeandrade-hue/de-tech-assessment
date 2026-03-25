# Challenge Notes

- Source bucket is expected to be `s3://de-tech-assessment-2022/data/`.
- Fetching is incremental by hour (checkpoint-based).
- Raw zone is preserved for possible future reprocessing with new business logic.
- Warehouse is SQLite to keep the solution simple and low cost.
- Event envelope follows metadata exactly: `event`, `on`, `at`, `data`, `organization_id`.
- Vehicle payload follows metadata exactly: `data.id`, `data.location.lat`, `data.location.lng`, `data.location.at`.
- Operating period payload follows metadata exactly: `data.id`, `data.start`, `data.finish`.

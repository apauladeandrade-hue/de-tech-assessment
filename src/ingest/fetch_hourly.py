"""
Fetch one hour of source files from S3 into the raw data lake.

Why this file exists:
- Keep ingestion incremental (hour by hour).
- Save a local raw copy even if source files disappear later.
- Update checkpoint state after each run.
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import os

import boto3
import yaml

from src.common.io import read_json, write_json
from src.common.logging_utils import get_logger
from src.common.time_window import floor_to_hour, hour_partition
from src.ingest.s3_paths import build_hour_prefix

logger = get_logger("fetch_hourly")


def load_settings():
    """Load YAML configuration."""
    with open("config/settings.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_target_hour(state_file: str, lookback_hours: int) -> datetime:
    """Decide which hour to process now."""
    state = read_json(state_file, default={})
    if "last_processed_hour_utc" in state:
        return datetime.fromisoformat(state["last_processed_hour_utc"]) + timedelta(hours=1)
    return floor_to_hour(datetime.now(timezone.utc)) - timedelta(hours=lookback_hours)


def main():
    cfg = load_settings()
    state_file = cfg["pipeline"]["state_file"]
    target_hour = get_target_hour(state_file, cfg["pipeline"]["lookback_hours_if_no_state"])
    part = hour_partition(target_hour)

    bucket = cfg["source"]["bucket"]
    prefix = build_hour_prefix(cfg["source"]["prefix"], part)
    local_base = Path(cfg["storage"]["data_lake_root"]) / cfg["storage"]["raw_zone"] / part
    local_base.mkdir(parents=True, exist_ok=True)

    # Connect to the S3 bucket
    s3 = boto3.client("s3")
    resp = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
    contents = resp.get("Contents", [])

    if not contents:
        logger.info(f"No files found for {prefix}")
    else:
        for obj in contents:
            key = obj["Key"]
            filename = os.path.basename(key)
            if not filename:
                continue
            out_path = local_base / filename
            s3.download_file(bucket, key, str(out_path))
            logger.info(f"Downloaded {key} -> {out_path}")

    write_json(state_file, {"last_processed_hour_utc": target_hour.isoformat()})
    logger.info(f"Updated state to {target_hour.isoformat()}")


if __name__ == "__main__":
    main()

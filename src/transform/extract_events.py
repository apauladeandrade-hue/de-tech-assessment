"""
Extract curated tables from raw JSON events described in the metadata PDF.

Raw envelope:
- event, on, at, data, organization_id
"""

from pathlib import Path
import json

import pandas as pd
import yaml

from src.common.logging_utils import get_logger

logger = get_logger("extract_events")


def load_settings():
    with open("config/settings.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _iter_raw_events(raw_dir: Path):
    """Yield JSON events from raw zone files (json/jsonl/txt)."""
    patterns = ("*.json", "*.jsonl", "*.txt")
    for pattern in patterns:
        for file_path in raw_dir.rglob(pattern):
            try:
                text = file_path.read_text(encoding="utf-8")
            except Exception as exc:
                logger.warning(f"Skipping unreadable file {file_path}: {exc}")
                continue

            # Try JSON array first.
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    for item in parsed:
                        if isinstance(item, dict):
                            yield item
                    continue
                if isinstance(parsed, dict):
                    yield parsed
                    continue
            except Exception:
                pass

            # Fallback: one JSON object per line.
            for line in text.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                    if isinstance(item, dict):
                        yield item
                except Exception:
                    continue


def main():
    cfg = load_settings()
    raw_dir = Path(cfg["storage"]["data_lake_root"]) / cfg["storage"]["raw_zone"]
    curated_dir = Path(cfg["storage"]["data_lake_root"]) / cfg["storage"]["curated_zone"]
    curated_dir.mkdir(parents=True, exist_ok=True)

    vehicle_rows = []
    period_rows = []
    all_rows = []

    for evt in _iter_raw_events(raw_dir):
        event_type = evt.get("event")
        entity = evt.get("on")
        event_at = evt.get("at")
        org_id = evt.get("organization_id")
        data = evt.get("data") or {}

        all_rows.append(
            {
                "event": event_type,
                "on": entity,
                "at": event_at,
                "organization_id": org_id,
            }
        )

        if entity == "vehicle":
            location = data.get("location") or {}
            vehicle_rows.append(
                {
                    "organization_id": org_id,
                    "event": event_type,
                    "event_at": event_at,
                    "vehicle_id": data.get("id"),
                    "location_lat": location.get("lat"),
                    "location_lng": location.get("lng"),
                    "location_at": location.get("at"),
                }
            )
        elif entity == "operating_period":
            period_rows.append(
                {
                    "organization_id": org_id,
                    "event": event_type,
                    "event_at": event_at,
                    "operating_period_id": data.get("id"),
                    "start": data.get("start"),
                    "finish": data.get("finish"),
                }
            )

    pd.DataFrame(all_rows, columns=["event", "on", "at", "organization_id"]).to_csv(
        curated_dir / "events.csv", index=False
    )
    pd.DataFrame(
        vehicle_rows,
        columns=["organization_id", "event", "event_at", "vehicle_id", "location_lat", "location_lng", "location_at"],
    ).to_csv(curated_dir / "vehicle_events.csv", index=False)
    pd.DataFrame(
        period_rows,
        columns=["organization_id", "event", "event_at", "operating_period_id", "start", "finish"],
    ).to_csv(curated_dir / "operating_period_events.csv", index=False)

    logger.info("Wrote curated files: events.csv, vehicle_events.csv, operating_period_events.csv")


if __name__ == "__main__":
    main()

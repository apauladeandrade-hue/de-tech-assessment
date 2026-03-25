"""
Build fact table: distance traveled by vehicle during each operating period.

Data model comes from metadata:
- vehicle events: data.id and data.location(lat,lng,at)
- operating_period events: data.id, data.start, data.finish
"""

from pathlib import Path
import math

import pandas as pd
import yaml

from src.common.logging_utils import get_logger

logger = get_logger("build_fact_trip_distance")


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def load_settings():
    with open("config/settings.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    cfg = load_settings()
    curated_dir = Path(cfg["storage"]["data_lake_root"]) / cfg["storage"]["curated_zone"]
    curated_dir.mkdir(parents=True, exist_ok=True)

    vehicle_path = curated_dir / "vehicle_events.csv"
    period_path = curated_dir / "operating_period_events.csv"
    out_path = curated_dir / "fact_vehicle_period_distance.csv"

    if not vehicle_path.exists() or not period_path.exists():
        pd.DataFrame(
            columns=["organization_id", "operating_period_id", "vehicle_id", "distance_km"]
        ).to_csv(out_path, index=False)
        logger.info("Curated input files missing; wrote empty fact file.")
        return

    vdf = pd.read_csv(vehicle_path)
    pdf = pd.read_csv(period_path)

    if vdf.empty or pdf.empty:
        pd.DataFrame(
            columns=["organization_id", "operating_period_id", "vehicle_id", "distance_km"]
        ).to_csv(out_path, index=False)
        logger.info("No curated records found; wrote empty fact file.")
        return

    # Use create events to define active period windows.
    periods = pdf[pdf["event"] == "create"].copy()
    periods["start"] = pd.to_datetime(periods["start"], errors="coerce", utc=True)
    periods["finish"] = pd.to_datetime(periods["finish"], errors="coerce", utc=True)
    periods = periods.dropna(subset=["organization_id", "operating_period_id", "start", "finish"])

    # Keep usable vehicle positions from register/update/deregister events.
    positions = vdf.copy()
    positions["location_at"] = pd.to_datetime(positions["location_at"], errors="coerce", utc=True)
    positions = positions.dropna(subset=["organization_id", "vehicle_id", "location_lat", "location_lng", "location_at"])

    if periods.empty or positions.empty:
        pd.DataFrame(
            columns=["organization_id", "operating_period_id", "vehicle_id", "distance_km"]
        ).to_csv(out_path, index=False)
        logger.info("No valid periods or positions; wrote empty fact file.")
        return

    # Assign each GPS point to period by organization + time window.
    joined = positions.merge(
        periods[["organization_id", "operating_period_id", "start", "finish"]],
        on="organization_id",
        how="inner",
    )
    joined = joined[
        (joined["location_at"] >= joined["start"]) &
        (joined["location_at"] <= joined["finish"])
    ].copy()

    if joined.empty:
        pd.DataFrame(
            columns=["organization_id", "operating_period_id", "vehicle_id", "distance_km"]
        ).to_csv(out_path, index=False)
        logger.info("No positions inside operating periods; wrote empty fact file.")
        return

    joined = joined.sort_values(["organization_id", "operating_period_id", "vehicle_id", "location_at"])
    key_cols = ["organization_id", "operating_period_id", "vehicle_id"]
    joined["prev_lat"] = joined.groupby(key_cols)["location_lat"].shift(1)
    joined["prev_lng"] = joined.groupby(key_cols)["location_lng"].shift(1)

    steps = joined.dropna(subset=["prev_lat", "prev_lng"]).copy()
    steps["step_km"] = steps.apply(
        lambda r: haversine_km(r["prev_lat"], r["prev_lng"], r["location_lat"], r["location_lng"]),
        axis=1,
    )

    fact = steps.groupby(key_cols, as_index=False)["step_km"].sum().rename(columns={"step_km": "distance_km"})
    fact.to_csv(out_path, index=False)
    logger.info(f"Wrote {out_path} ({len(fact)} rows)")


if __name__ == "__main__":
    main()

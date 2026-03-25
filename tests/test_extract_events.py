"""Simple tests for raw metadata envelope rules."""

import pandas as pd


def test_raw_envelope_required_keys():
    """Metadata envelope requires event, on, at, data, organization_id."""
    df_ok = pd.DataFrame(
        {
            "event": ["update"],
            "on": ["vehicle"],
            "at": ["2026-03-23T10:00:00Z"],
            "data": [{"id": "v1"}],
            "organization_id": ["org-1"],
        }
    )
    df_bad = pd.DataFrame({"vehicle_id": ["v1"], "timestamp": ["2026-03-23T10:00:00Z"]})

    required = {"event", "on", "at", "data", "organization_id"}
    assert required.issubset(df_ok.columns)
    assert not required.issubset(df_bad.columns)

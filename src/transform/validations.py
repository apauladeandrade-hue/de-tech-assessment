import pandas as pd


def require_columns(df: pd.DataFrame, cols: list[str]) -> None:
    """Raise error when required columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

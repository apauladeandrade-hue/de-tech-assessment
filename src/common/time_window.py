from datetime import datetime, timedelta, timezone

def floor_to_hour(dt: datetime) -> datetime:
    """Round a datetime down to the exact hour."""
    return dt.replace(minute=0, second=0, microsecond=0)

def now_utc_hour() -> datetime:
    """Current UTC time, rounded to hour."""
    return floor_to_hour(datetime.now(timezone.utc))

def previous_hour(dt: datetime) -> datetime:
    """Get the hour immediately before dt."""
    return dt - timedelta(hours=1)
    
def hour_partition(dt: datetime) -> str:
    """Build partition path in YYYY/MM/DD/HH format."""
    return dt.strftime("%Y/%m/%d/%H")
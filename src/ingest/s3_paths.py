def build_hour_prefix(base_prefix: str, hour_partition: str) -> str:
    """Create source prefix for one hour partition."""
    return f"{base_prefix.rstrip('/')}/{hour_partition}/"
import json
from pathlib import Path


def ensure_parent(path: str) -> None:
    """Create parent folders for a file path if needed."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)

def read_json(path: str, default=None):
    """Read JSON file, returning default when file does not exist."""
    p = Path(path)
    if not p.exists():
        return {} if default is None else default
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)
        
def write_json(path: str, data) -> None:
    """Write data to JSON, creating parent directories automatically."""
    ensure_parent(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
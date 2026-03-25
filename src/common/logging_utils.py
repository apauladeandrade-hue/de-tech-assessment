import logging

def get_logger(name: str):
    """Return a shared logger format for all pipeline modules."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    return logging.getLogger(name)
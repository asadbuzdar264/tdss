import time
import math
from datetime import datetime, timezone

def now_millis() -> int:
    """Returns the current time in milliseconds."""
    return int(time.time() * 1000)

def dt_to_millis(dt: datetime) -> int:
    """Converts a datetime object to milliseconds."""
    return int(dt.replace(tzinfo=timezone.utc).timestamp() * 1000)

def millis_to_dt(millis: int) -> datetime:
    """Converts milliseconds to a datetime object (UTC)."""
    return datetime.fromtimestamp(millis / 1000, tz=timezone.utc)

def str_to_dt(date_str: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> datetime:
    """Parses a date string to a datetime object."""
    return datetime.strptime(date_str, fmt).replace(tzinfo=timezone.utc)

def round_down(value: float, decimals: int = 2) -> float:
    """
    Rounds a number down to a specific number of decimal places.
    Useful for price and volume calculations where precision matters.
    """
    factor = 10 ** decimals
    return math.floor(value * factor) / factor

def calc_change(start: float, end: float) -> float:
    """Calculates the percentage change between two values."""
    if start == 0:
        return 0.0
    return ((end - start) / start) * 100

def timeframe_to_ms(timeframe: str) -> int:
    """
    Converts a timeframe string (e.g., '1m', '1h', '1d') to milliseconds.
    """
    unit = timeframe[-1]
    value = int(timeframe[:-1])
    
    if unit == 'm':
        return value * 60 * 1000
    elif unit == 'h':
        return value * 60 * 60 * 1000
    elif unit == 'd':
        return value * 24 * 60 * 60 * 1000
    elif unit == 'w':
        return value * 7 * 24 * 60 * 60 * 1000
    else:
        raise ValueError(f"Unsupported timeframe unit: {unit}")

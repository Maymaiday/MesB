from datetime import datetime, timezone
from dateutil import parser

def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        dt = parser.parse(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None

def normalize_datetime(value: str | None) -> str:
    dt = parse_datetime(value)
    if not dt:
        return ""
    return dt.replace(microsecond=0).isoformat()

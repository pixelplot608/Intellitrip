"""
In-memory availability store. Key: (type, entity_id, date_str).
Seats/rooms decrease when booking is made.
"""
import threading
from typing import Any

_store: dict[tuple[str, str, str], int] = {}
_lock = threading.Lock()

def _key(btype: str, entity_id: str, date_str: str) -> tuple[str, str, str]:
    return (btype, str(entity_id).strip(), str(date_str).strip())

def get_availability(btype: str, entity_id: str, date_str: str, default: int = 0) -> int:
    with _lock:
        return _store.get(_key(btype, entity_id, date_str), default)

def set_availability(btype: str, entity_id: str, date_str: str, count: int) -> None:
    with _lock:
        _store[_key(btype, entity_id, date_str)] = max(0, count)

def reduce_availability(btype: str, entity_id: str, date_str: str, by: int = 1) -> bool:
    """Reduce availability by `by`. Returns True if successful (had enough)."""
    with _lock:
        k = _key(btype, entity_id, date_str)
        current = _store.get(k)
        if current is None:
            return False
        if current < by:
            return False
        _store[k] = current - by
        return True

def ensure_availability(btype: str, entity_id: str, date_str: str, initial_count: int) -> int:
    """Ensure key exists with at least initial_count; return current count (may be higher if already set)."""
    with _lock:
        k = _key(btype, entity_id, date_str)
        if k not in _store:
            _store[k] = initial_count
        return _store[k]

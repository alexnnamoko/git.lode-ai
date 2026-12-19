"""Local append-only JSONL audit storage for harness events.

The file survives Streamlit reruns/refreshes on a persistent local filesystem.
Streamlit Community Cloud local disk may be reset when an instance is replaced;
this is not a cloud database or guaranteed cross-deployment persistence.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
from threading import Lock

_LOCK = Lock()
DEFAULT_PATH = Path(os.getenv("LODE_AUDIT_PATH", "data/harness_audit.jsonl"))


def _path(path=None) -> Path:
    return Path(path or DEFAULT_PATH)


def append_record(record: dict, path=None) -> None:
    target = _path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, default=str)
    with _LOCK, target.open("a", encoding="utf-8") as stream:
        stream.write(line + "\n")


def load_records(path=None, limit: int = 500) -> list[dict]:
    target = _path(path)
    if not target.exists():
        return []
    records=[]
    with _LOCK, target.open("r", encoding="utf-8") as stream:
        for line in stream:
            try:
                item=json.loads(line)
                if isinstance(item, dict): records.append(item)
            except json.JSONDecodeError:
                continue
    return records[-max(1, int(limit)):]


def clear_records(path=None) -> None:
    target=_path(path)
    with _LOCK:
        if target.exists(): target.unlink()

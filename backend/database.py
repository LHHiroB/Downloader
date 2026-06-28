import json
from typing import List, Dict, Any
from pathlib import Path
from .models import DownloadTask

HISTORY_FILE = Path(__file__).resolve().parent / "history.json"

def load_history() -> List[Dict[str, Any]]:
    if not HISTORY_FILE.exists():
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []

def save_history(tasks: List[DownloadTask]) -> None:
    history = [task.model_dump() for task in tasks if task.status in ("completed", "failed", "skipped")]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=4)

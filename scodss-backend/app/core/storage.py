from __future__ import annotations
from typing import Dict, List, Optional
from threading import Lock
from datetime import datetime
import copy

from ..models.schemas import Submission

class InMemoryStore:
    def __init__(self) -> None:
        self._items: Dict[int, Dict] = {}
        self._next_id: int = 1
        self._lock = Lock()

    def _now(self) -> datetime:
        return datetime.utcnow()

    def create(self, data: Dict) -> Dict:
        with self._lock:
            new_id = self._next_id
            self._next_id += 1
        record = {
            "id": new_id,
            "created_at": self._now().isoformat() + "Z",
            "status": "pending",
            **data,
        }
        with self._lock:
            self._items[new_id] = record
        return record

    def list(self) -> List[Dict]:
        with self._lock:
            return [copy.deepcopy(v) for _, v in sorted(self._items.items())]

    def get(self, id_: int) -> Optional[Dict]:
        with self._lock:
            item = self._items.get(id_)
            return copy.deepcopy(item) if item else None

    def update(self, id_: int, updates: Dict) -> Optional[Dict]:
        with self._lock:
            item = self._items.get(id_)
            if not item:
                return None
            for k, v in updates.items():
                if v is not None:
                    item[k] = v
            return copy.deepcopy(item)

store = InMemoryStore()

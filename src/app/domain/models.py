from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Observation:
    project_id: str
    country: str
    category_id: str
    category_name: str
    subcriterion_id: str
    subcriterion_name: str
    raw_value: Optional[float]
    unit: str
    direction: int
    source_urls: str = ""
    notes: str = ""
    updated_at: str = ""

    @staticmethod
    def now_iso() -> str:
        return datetime.utcnow().isoformat()


@dataclass
class Weight:
    level: str
    category_id: str
    subcriterion_id: Optional[str]
    weight_value: float
    profile_name: str = "default"

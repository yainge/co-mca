from __future__ import annotations

import json
import shutil
from datetime import datetime
from pathlib import Path

import pandas as pd

from app.data.repository import ProjectRepository
from app.domain.criteria import DEFAULT_CATEGORIES, DEFAULT_SUBCRITERIA


class CSVProjectRepository(ProjectRepository):
    def __init__(self, base_dir: str = "data/projects") -> None:
        self.base = Path(base_dir)
        self.base.mkdir(parents=True, exist_ok=True)

    def project_path(self, slug: str) -> Path:
        return self.base / slug

    def list_projects(self) -> list[str]:
        return sorted([p.name for p in self.base.iterdir() if p.is_dir()])

    def ensure_default(self) -> str:
        slug = "default"
        if not self.project_path(slug).exists():
            self.create_blank_project(slug)
        return slug

    def create_blank_project(self, slug: str) -> None:
        p = self.project_path(slug)
        p.mkdir(parents=True, exist_ok=True)
        observations: list[dict] = []
        now = datetime.utcnow().isoformat()
        for sub in DEFAULT_SUBCRITERIA:
            category_name = next(c.name for c in DEFAULT_CATEGORIES if c.id == sub.category_id)
            observations.append(
                {
                    "project_id": slug,
                    "country": "",
                    "category_id": sub.category_id,
                    "category_name": category_name,
                    "subcriterion_id": sub.id,
                    "subcriterion_name": sub.name,
                    "raw_value": "",
                    "unit": sub.unit,
                    "direction": sub.direction,
                    "source_urls": "",
                    "notes": "",
                    "updated_at": now,
                }
            )
        pd.DataFrame(observations).to_csv(p / "observations.csv", index=False)

        weights = []
        for c in DEFAULT_CATEGORIES:
            weights.append(
                {
                    "level": "category",
                    "category_id": c.id,
                    "subcriterion_id": "",
                    "weight_value": c.default_weight,
                    "profile_name": "default",
                }
            )
        for s in DEFAULT_SUBCRITERIA:
            weights.append(
                {
                    "level": "subcriterion",
                    "category_id": s.category_id,
                    "subcriterion_id": s.id,
                    "weight_value": s.default_weight,
                    "profile_name": "default",
                }
            )
        pd.DataFrame(weights).to_csv(p / "weights.csv", index=False)
        (p / "metadata.json").write_text(json.dumps({"project_slug": slug, "created_at": now}, indent=2))

    def duplicate_project(self, source_slug: str, target_slug: str) -> None:
        shutil.copytree(self.project_path(source_slug), self.project_path(target_slug), dirs_exist_ok=False)

    def load_observations(self, project_slug: str) -> pd.DataFrame:
        return pd.read_csv(self.project_path(project_slug) / "observations.csv")

    def save_observations(self, project_slug: str, df: pd.DataFrame) -> None:
        df.to_csv(self.project_path(project_slug) / "observations.csv", index=False)

    def load_weights(self, project_slug: str) -> pd.DataFrame:
        return pd.read_csv(self.project_path(project_slug) / "weights.csv")

    def save_weights(self, project_slug: str, df: pd.DataFrame) -> None:
        df.to_csv(self.project_path(project_slug) / "weights.csv", index=False)

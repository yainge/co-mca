from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class ProjectRepository(ABC):
    @abstractmethod
    def list_projects(self) -> list[str]: ...

    @abstractmethod
    def load_observations(self, project_slug: str) -> pd.DataFrame: ...

    @abstractmethod
    def save_observations(self, project_slug: str, df: pd.DataFrame) -> None: ...

    @abstractmethod
    def load_weights(self, project_slug: str) -> pd.DataFrame: ...

    @abstractmethod
    def save_weights(self, project_slug: str, df: pd.DataFrame) -> None: ...

    @abstractmethod
    def ensure_default(self) -> str: ...

    @abstractmethod
    def duplicate_project(self, source_slug: str, target_slug: str) -> None: ...

    @abstractmethod
    def create_blank_project(self, slug: str) -> None: ...

    @abstractmethod
    def project_path(self, slug: str) -> Path: ...

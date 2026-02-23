from __future__ import annotations

import pandas as pd


REQUIRED_OBS_COLUMNS = [
    "project_id",
    "country",
    "category_id",
    "category_name",
    "subcriterion_id",
    "subcriterion_name",
    "raw_value",
    "unit",
    "direction",
    "source_urls",
    "notes",
    "updated_at",
]

REQUIRED_WEIGHT_COLUMNS = [
    "level",
    "category_id",
    "subcriterion_id",
    "weight_value",
    "profile_name",
]


def validate_observations(df: pd.DataFrame) -> list[str]:
    errors: list[str] = []
    missing = [c for c in REQUIRED_OBS_COLUMNS if c not in df.columns]
    if missing:
        errors.append(f"Missing observation columns: {missing}")
    if "raw_value" in df.columns:
        invalid = pd.to_numeric(df["raw_value"], errors="coerce")
        if invalid.notna().sum() < df["raw_value"].notna().sum():
            errors.append("raw_value must be numeric")
    if "direction" in df.columns and not set(df["direction"].dropna().astype(int).unique()).issubset({0, 1}):
        errors.append("direction must be 0 or 1")
    return errors


def validate_weights(df: pd.DataFrame) -> list[str]:
    errors: list[str] = []
    missing = [c for c in REQUIRED_WEIGHT_COLUMNS if c not in df.columns]
    if missing:
        errors.append(f"Missing weight columns: {missing}")
        return errors
    for profile_name, profile_df in df.groupby("profile_name"):
        cats = profile_df[profile_df["level"] == "category"]
        if not cats.empty and abs(cats["weight_value"].sum() - 1.0) > 1e-6:
            errors.append(f"Category weights must sum to 1 for profile {profile_name}")
        for category_id, sub_df in profile_df[profile_df["level"] == "subcriterion"].groupby("category_id"):
            if abs(sub_df["weight_value"].sum() - 1.0) > 1e-6:
                errors.append(
                    f"Subcriterion weights must sum to 1 for category {category_id} profile {profile_name}"
                )
    return errors

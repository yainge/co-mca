from __future__ import annotations

import pandas as pd


def build_snapshot(
    normalized_df: pd.DataFrame,
    category_scores: pd.DataFrame,
    overall_scores: pd.DataFrame,
) -> pd.DataFrame:
    snap = normalized_df[["country", "category_id", "subcriterion_id", "raw_value", "normalized_value"]].copy()
    snap = snap.merge(category_scores, on=["country", "category_id"], how="left")
    snap = snap.merge(overall_scores, on=["country"], how="left")
    return snap

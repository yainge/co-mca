from __future__ import annotations

import pandas as pd


def normalize_selected(df: pd.DataFrame, selected_countries: list[str]) -> pd.DataFrame:
    selected = df[df["country"].isin(selected_countries)].copy()
    if selected.empty:
        return selected

    counts = selected.groupby("subcriterion_id")["country"].nunique()
    complete_subcriteria = counts[counts == len(selected_countries)].index.tolist()
    complete = selected[selected["subcriterion_id"].isin(complete_subcriteria)].copy()
    if complete.empty:
        complete["normalized_value"] = []
        return complete

    complete["raw_value"] = pd.to_numeric(complete["raw_value"], errors="coerce")

    def min_max(group: pd.DataFrame) -> pd.Series:
        min_v = group["raw_value"].min()
        max_v = group["raw_value"].max()
        if pd.isna(min_v) or pd.isna(max_v):
            base = pd.Series([float("nan")] * len(group), index=group.index)
        elif max_v == min_v:
            base = pd.Series([1.0] * len(group), index=group.index)
        else:
            base = (group["raw_value"] - min_v) / (max_v - min_v)
        directions = group["direction"].astype(int)
        return base.where(directions == 1, 1 - base)

    complete["normalized_value"] = complete.groupby("subcriterion_id", group_keys=False).apply(min_max)
    return complete

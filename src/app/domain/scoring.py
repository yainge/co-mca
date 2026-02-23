from __future__ import annotations

import pandas as pd


def normalize_percentage_weights(weights_df: pd.DataFrame) -> pd.DataFrame:
    out = weights_df.copy()
    if out["weight_value"].max() > 1.0:
        out["weight_value"] = out["weight_value"] / 100.0
    return out


def compute_scores(
    observations_df: pd.DataFrame,
    normalized_df: pd.DataFrame,
    weights_df: pd.DataFrame,
    profile_name: str,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if normalized_df.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    w = normalize_percentage_weights(weights_df)
    w = w[w["profile_name"] == profile_name]
    category_w = w[w["level"] == "category"][["category_id", "weight_value"]].rename(
        columns={"weight_value": "category_weight"}
    )
    sub_w = w[w["level"] == "subcriterion"][["category_id", "subcriterion_id", "weight_value"]].rename(
        columns={"weight_value": "sub_weight"}
    )

    merged = normalized_df.merge(sub_w, on=["category_id", "subcriterion_id"], how="inner")
    merged["weighted_sub"] = merged["normalized_value"] * merged["sub_weight"]

    category_scores = (
        merged.groupby(["country", "category_id"], as_index=False)["weighted_sub"].sum().rename(
            columns={"weighted_sub": "category_score"}
        )
    )

    cat_with_w = category_scores.merge(category_w, on="category_id", how="inner")
    cat_with_w["weighted_cat"] = cat_with_w["category_score"] * cat_with_w["category_weight"]
    overall = (
        cat_with_w.groupby("country", as_index=False)["weighted_cat"].sum().rename(
            columns={"weighted_cat": "overall_score"}
        )
    )
    return merged, category_scores, overall

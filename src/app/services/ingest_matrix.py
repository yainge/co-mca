from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"Category", "Sub-Criteria", "Weight"}


def ingest_matrix_csv(file_path: str, project_id: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(file_path)
    if not REQUIRED_COLUMNS.issubset(set(df.columns)):
        raise ValueError(f"Matrix CSV missing required columns: {REQUIRED_COLUMNS}")

    countries = [c for c in df.columns if c not in ["Category", "Sub-Criteria", "Weight"] and "Normalized" not in c and "Score" not in c]
    current_category_id = ""
    current_category_name = ""
    category_weights: dict[str, float] = {}
    obs_rows: list[dict] = []
    weight_rows: list[dict] = []
    now = datetime.utcnow().isoformat()

    for _, row in df.iterrows():
        sub = str(row["Sub-Criteria"]).strip() if pd.notna(row["Sub-Criteria"]) else ""
        cat = str(row["Category"]).strip() if pd.notna(row["Category"]) else ""
        weight = row["Weight"]

        if sub == "" and cat:
            current_category_id = cat.split(" ")[0]
            current_category_name = cat
            category_weights[current_category_id] = float(weight)
            continue

        if sub:
            sub_id = sub.split(" ")[0]
            sub_name = sub[len(sub_id) :].strip(" -")
            for country in countries:
                obs_rows.append(
                    {
                        "project_id": project_id,
                        "country": country,
                        "category_id": current_category_id,
                        "category_name": current_category_name,
                        "subcriterion_id": sub_id,
                        "subcriterion_name": sub_name or sub,
                        "raw_value": row[country] if pd.notna(row[country]) else "",
                        "unit": "",
                        "direction": 1,
                        "source_urls": "",
                        "notes": "",
                        "updated_at": now,
                    }
                )
            weight_rows.append(
                {
                    "level": "subcriterion",
                    "category_id": current_category_id,
                    "subcriterion_id": sub_id,
                    "weight_value": float(weight) / (100.0 if float(weight) > 1 else 1),
                    "profile_name": "default",
                }
            )

    for cid, cweight in category_weights.items():
        weight_rows.append(
            {
                "level": "category",
                "category_id": cid,
                "subcriterion_id": "",
                "weight_value": float(cweight),
                "profile_name": "default",
            }
        )

    return pd.DataFrame(obs_rows), pd.DataFrame(weight_rows)


def ingest_if_present(repo_base: str = "data/projects", matrix_file: str = "Country Criteria Matrix(Scoring Main).csv") -> bool:
    matrix = Path(matrix_file)
    if not matrix.exists():
        return False
    from app.data.csv_repo import CSVProjectRepository

    repo = CSVProjectRepository(repo_base)
    repo.ensure_default()
    obs, weights = ingest_matrix_csv(str(matrix), "default")
    repo.save_observations("default", obs)
    repo.save_weights("default", weights)
    return True

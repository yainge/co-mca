import pandas as pd

from app.domain.normalization import normalize_selected


def test_min_max_with_direction():
    df = pd.DataFrame(
        [
            {"country": "A", "subcriterion_id": "1", "raw_value": 10, "direction": 1},
            {"country": "B", "subcriterion_id": "1", "raw_value": 20, "direction": 1},
            {"country": "A", "subcriterion_id": "2", "raw_value": 10, "direction": 0},
            {"country": "B", "subcriterion_id": "2", "raw_value": 20, "direction": 0},
        ]
    )
    out = normalize_selected(df, ["A", "B"])
    v1 = out[out["subcriterion_id"] == "1"].sort_values("country")["normalized_value"].tolist()
    v2 = out[out["subcriterion_id"] == "2"].sort_values("country")["normalized_value"].tolist()
    assert v1 == [0.0, 1.0]
    assert v2 == [1.0, 0.0]


def test_excludes_incomplete_subcriteria():
    df = pd.DataFrame(
        [
            {"country": "A", "subcriterion_id": "1", "raw_value": 10, "direction": 1},
            {"country": "B", "subcriterion_id": "1", "raw_value": 20, "direction": 1},
            {"country": "A", "subcriterion_id": "2", "raw_value": 10, "direction": 1},
        ]
    )
    out = normalize_selected(df, ["A", "B"])
    assert set(out["subcriterion_id"].unique()) == {"1"}

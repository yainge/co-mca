import pandas as pd

from app.domain.scoring import compute_scores, normalize_percentage_weights
from app.domain.validation import validate_weights


def test_weight_normalization_and_validation():
    w = pd.DataFrame(
        [
            {"level": "category", "category_id": "1", "subcriterion_id": "", "weight_value": 60.0, "profile_name": "default"},
            {"level": "category", "category_id": "2", "subcriterion_id": "", "weight_value": 40.0, "profile_name": "default"},
            {"level": "subcriterion", "category_id": "1", "subcriterion_id": "1.1", "weight_value": 100.0, "profile_name": "default"},
            {"level": "subcriterion", "category_id": "2", "subcriterion_id": "2.1", "weight_value": 100.0, "profile_name": "default"},
        ]
    )
    wn = normalize_percentage_weights(w)
    assert abs(wn[wn["level"] == "category"]["weight_value"].sum() - 1.0) < 1e-6
    assert validate_weights(wn) == []


def test_scoring_aggregation():
    obs = pd.DataFrame(
        [
            {"country": "A", "category_id": "1", "subcriterion_id": "1.1", "raw_value": 10, "direction": 1},
            {"country": "B", "category_id": "1", "subcriterion_id": "1.1", "raw_value": 20, "direction": 1},
            {"country": "A", "category_id": "2", "subcriterion_id": "2.1", "raw_value": 20, "direction": 1},
            {"country": "B", "category_id": "2", "subcriterion_id": "2.1", "raw_value": 10, "direction": 1},
        ]
    )
    norm = obs.copy()
    norm["normalized_value"] = [0.0, 1.0, 1.0, 0.0]
    w = pd.DataFrame(
        [
            {"level": "category", "category_id": "1", "subcriterion_id": "", "weight_value": 0.5, "profile_name": "default"},
            {"level": "category", "category_id": "2", "subcriterion_id": "", "weight_value": 0.5, "profile_name": "default"},
            {"level": "subcriterion", "category_id": "1", "subcriterion_id": "1.1", "weight_value": 1.0, "profile_name": "default"},
            {"level": "subcriterion", "category_id": "2", "subcriterion_id": "2.1", "weight_value": 1.0, "profile_name": "default"},
        ]
    )
    _, _, overall = compute_scores(obs, norm, w, "default")
    vals = dict(zip(overall["country"], overall["overall_score"]))
    assert vals["A"] == 0.5
    assert vals["B"] == 0.5

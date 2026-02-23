from pathlib import Path

from app.services.ingest_matrix import ingest_matrix_csv


def test_ingest_matrix_to_long_table(tmp_path: Path):
    csv = tmp_path / "m.csv"
    csv.write_text(
        "Category,Sub-Criteria,Weight,France,Germany\n"
        "1.00 Market Size,,0.5,,\n"
        ",1.10 Population,50,10,20\n"
        ",1.20 GDP,50,30,40\n"
    )
    obs, weights = ingest_matrix_csv(str(csv), "default")
    assert len(obs) == 4
    assert set(obs["subcriterion_id"]) == {"1.10", "1.20"}
    assert set(weights["level"]) == {"category", "subcriterion"}

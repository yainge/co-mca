# Market Evaluation Dashboard

Dash + Plotly application for comparing up to 5 countries with weighted multi-criteria scoring.

## Setup / install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Run locally

```bash
python scripts/start.py
```

## Run tests

```bash
pytest
```

## Project structure

- `src/app/domain`: criteria, validation, normalization, scoring logic.
- `src/app/data`: repository abstraction and CSV implementation.
- `src/app/ui`: page layouts and main app layout.
- `src/app/services`: ingestion and snapshot export helpers.
- `data/projects/<slug>`: project datasets (`observations.csv`, `weights.csv`, `metadata.json`).

## Add a new country

1. Open **Data Editor** page.
2. Enter country name in the input.
3. Click **Add Country**.
4. Fill `raw_value` cells for each sub-criterion and click **Save Observations**.

## How weights work

- Category weights must sum to 1 for each profile.
- Sub-criterion weights must sum to 1 within each category and profile.
- Values entered as percentages are normalized to fractions for scoring.

## Missing values and scoring

- The app includes a sub-criterion only if every selected country has a value.
- Incomplete sub-criteria are excluded from charts and scoring.
- If no sub-criteria are eligible, scores are hidden and a message is shown.

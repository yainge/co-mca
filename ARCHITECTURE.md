# Architecture

## Layering

- **Domain (`src/app/domain`)**: pure functions and models for normalization, completeness checks, weight validation, and scoring.
- **Data (`src/app/data`)**: repository interfaces and CSV-backed persistence implementation.
- **UI (`src/app/ui`)**: Dash layout pages and page container.
- **Services (`src/app/services`)**: data ingestion adapter and snapshot export composition.

This separation keeps scoring and validation testable independently from Dash callbacks.

## CSV now, SQLite later

The app uses `ProjectRepository` as the contract. `CSVProjectRepository` is the current default implementation.
A future SQLite repository can implement the same methods and be wired in `main.py` without changing domain logic.

## Extension points

- Add categorical criteria by extending normalization/scoring to support encoders.
- Add ML-based recommendation layers in `services` using the normalized output matrix.
- Add role-based workflows by replacing in-memory UI state with API/session backed state.

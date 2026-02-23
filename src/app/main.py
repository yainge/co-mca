from __future__ import annotations

import base64
import io
import zipfile
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, State, dcc, html

from app.data.csv_repo import CSVProjectRepository
from app.domain.normalization import normalize_selected
from app.domain.scoring import compute_scores
from app.domain.validation import validate_observations, validate_weights
from app.services.snapshot_export import build_snapshot
from app.theme import plot_layout_defaults
from app.ui.layout import app_layout
from app.ui.pages import data_editor, projects, viz, weights

repo = CSVProjectRepository()
default_project = repo.ensure_default()

app = Dash(__name__, suppress_callback_exceptions=True)
app.title = "Market Evaluation Dashboard"
app.layout = app_layout(repo.list_projects(), default_project)


def _read(project: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    return repo.load_observations(project), repo.load_weights(project)


@app.callback(Output("page-content", "children"), Input("page-tabs", "value"), Input("active-project", "data"))
def render_page(tab: str, project_slug: str):
    obs, w = _read(project_slug)
    if tab == "projects":
        return projects.layout(repo.list_projects(), project_slug)
    if tab == "data":
        return data_editor.layout(obs)
    if tab == "weights":
        return weights.layout(w)
    countries = sorted([c for c in obs["country"].dropna().unique().tolist() if str(c).strip()])
    profiles = sorted(w["profile_name"].unique().tolist()) if not w.empty else ["default"]
    return viz.layout(countries, profiles)


@app.callback(
    Output("active-project", "data"),
    Output("project-status", "children"),
    Input("project-selector", "value"),
    Input("create-project", "n_clicks"),
    Input("duplicate-project", "n_clicks"),
    State("active-project", "data"),
    State("new-project-name", "value"),
    prevent_initial_call=True,
)
def switch_or_manage_project(selected, n_create, n_dup, active, new_name):
    triggered = ctx_trigger()
    try:
        if triggered == "project-selector":
            return selected, f"Active project: {selected}"
        if not new_name:
            return active, "Provide a project slug"
        if triggered == "create-project":
            repo.create_blank_project(new_name)
            return new_name, f"Created project {new_name}"
        if triggered == "duplicate-project":
            repo.duplicate_project(active, new_name)
            return new_name, f"Duplicated {active} to {new_name}"
    except Exception as exc:
        return active, str(exc)
    return active, "No action"


def ctx_trigger() -> str:
    from dash import ctx

    return ctx.triggered_id or ""


@app.callback(
    Output("observations-table", "data"),
    Output("data-save-status", "children"),
    Input("add-country", "n_clicks"),
    Input("save-observations", "n_clicks"),
    State("new-country", "value"),
    State("observations-table", "data"),
    State("active-project", "data"),
    prevent_initial_call=True,
)
def update_observations(_, __, new_country, table_data, active):
    df = pd.DataFrame(table_data)
    trig = ctx_trigger()
    if trig == "add-country" and new_country:
        if new_country in df["country"].astype(str).unique().tolist():
            return table_data, "Country already exists"
        template = df[df["country"].astype(str).str.strip() == ""].copy()
        if template.empty:
            template = df.drop_duplicates("subcriterion_id").copy()
        template["country"] = new_country
        template["project_id"] = active
        template["raw_value"] = ""
        template["updated_at"] = datetime.utcnow().isoformat()
        df = pd.concat([df, template], ignore_index=True)
        return df.to_dict("records"), f"Added {new_country}"

    errors = validate_observations(df)
    if errors:
        return table_data, "; ".join(errors)
    repo.save_observations(active, df)
    return df.to_dict("records"), "Saved"


@app.callback(
    Output("weights-table", "data"),
    Output("weights-status", "children"),
    Input("create-profile", "n_clicks"),
    Input("save-weights", "n_clicks"),
    State("new-profile", "value"),
    State("weights-table", "data"),
    State("active-project", "data"),
    prevent_initial_call=True,
)
def update_weights(_, __, new_profile, table_data, active):
    df = pd.DataFrame(table_data)
    trig = ctx_trigger()
    if trig == "create-profile" and new_profile:
        if new_profile in df["profile_name"].unique().tolist():
            return table_data, "Profile exists"
        copy_df = df[df["profile_name"] == "default"].copy()
        copy_df["profile_name"] = new_profile
        df = pd.concat([df, copy_df], ignore_index=True)
        return df.to_dict("records"), f"Profile {new_profile} created"
    errs = validate_weights(df)
    if errs:
        return table_data, "; ".join(errs)
    repo.save_weights(active, df)
    return df.to_dict("records"), "Saved"


@app.callback(
    Output("category-bars", "figure"),
    Output("category-radar", "figure"),
    Output("sub-heatmap", "figure"),
    Output("parallel-coords", "figure"),
    Output("viz-status", "children"),
    Input("viz-countries", "value"),
    Input("viz-category", "value"),
    Input("viz-value-mode", "value"),
    Input("viz-profile", "value"),
    State("active-project", "data"),
)
def update_viz(selected_countries, category_filter, value_mode, profile, active):
    empty = px.scatter(title="No data")
    if not selected_countries:
        return empty, empty, empty, empty, "Select countries"
    if len(selected_countries) > 5:
        return empty, empty, empty, empty, "Select up to 5 countries"
    obs, w = _read(active)
    normalized = normalize_selected(obs, selected_countries)
    excluded = obs[obs["country"].isin(selected_countries)]["subcriterion_id"].nunique() - normalized["subcriterion_id"].nunique()
    if category_filter and category_filter != "all":
        normalized = normalized[normalized["category_id"] == category_filter]
    merged, category_scores, overall_scores = compute_scores(obs, normalized, w, profile)
    if normalized.empty:
        return empty, empty, empty, empty, "No eligible sub-criteria for selected countries"

    bar = px.bar(category_scores, x="category_id", y="category_score", color="country", barmode="group")
    radar = px.line_polar(category_scores, r="category_score", theta="category_id", color="country", line_close=True)
    heat_field = "normalized_value" if value_mode == "normalized" else "raw_value"
    heat_df = normalized.pivot(index="subcriterion_id", columns="country", values=heat_field).reset_index()
    heat = px.imshow(heat_df.set_index("subcriterion_id"), aspect="auto")
    pc = px.parallel_coordinates(normalized, dimensions=["normalized_value"], color="normalized_value")
    for fig in [bar, radar, heat, pc]:
        fig.update_layout(**plot_layout_defaults())
    return bar, radar, heat, pc, f"Excluded {excluded} sub-criteria due to missing values"


@app.callback(
    Output("download-snapshot", "data"),
    Input("export-snapshot", "n_clicks"),
    State("viz-countries", "value"),
    State("viz-profile", "value"),
    State("active-project", "data"),
    prevent_initial_call=True,
)
def export_snapshot(_, countries, profile, active):
    obs, w = _read(active)
    normalized = normalize_selected(obs, countries or [])
    merged, category_scores, overall_scores = compute_scores(obs, normalized, w, profile or "default")
    snap = build_snapshot(normalized, category_scores, overall_scores)
    return dcc.send_data_frame(snap.to_csv, "snapshot.csv", index=False)


@app.callback(
    Output("download-project-zip", "data"),
    Input("export-project", "n_clicks"),
    State("active-project", "data"),
    prevent_initial_call=True,
)
def export_project(_, active):
    project_dir = repo.project_path(active)

    def write_zip(bytes_io: io.BytesIO):
        with zipfile.ZipFile(bytes_io, "w") as zf:
            for name in ["observations.csv", "weights.csv", "metadata.json"]:
                zf.write(project_dir / name, arcname=f"{active}/{name}")

    return dcc.send_bytes(write_zip, f"{active}.zip")


@app.callback(
    Output("import-status", "children"),
    Input("import-upload", "contents"),
    State("import-upload", "filename"),
    State("active-project", "data"),
    prevent_initial_call=True,
)
def import_project(contents, filename, active):
    if not contents:
        return "No file"
    _, content_string = contents.split(",", 1)
    decoded = base64.b64decode(content_string)
    p = repo.project_path(active)
    if filename.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(decoded), "r") as zf:
            zf.extractall(p)
        return "Imported zip"
    if filename.endswith(".csv"):
        (p / "observations.csv").write_bytes(decoded)
        return "Imported observations CSV"
    return "Unsupported upload"


if __name__ == "__main__":
    app.run(debug=True)

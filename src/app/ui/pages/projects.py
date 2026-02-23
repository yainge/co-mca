from __future__ import annotations

from dash import dcc, html

from app.theme import card_style


def layout(projects: list[str], current: str):
    return html.Div(
        [
            html.Div(
                [
                    html.H3("Projects"),
                    dcc.Dropdown(id="project-selector", options=projects, value=current, clearable=False),
                    dcc.Input(id="new-project-name", placeholder="new-project-slug"),
                    html.Button("Create New Project", id="create-project", n_clicks=0),
                    html.Button("Duplicate Project", id="duplicate-project", n_clicks=0),
                    html.Div(id="project-status"),
                ],
                style=card_style(),
            ),
            html.Div(
                [
                    html.H4("Import/Export"),
                    dcc.Upload(id="import-upload", children=html.Button("Upload ZIP/CSV"), multiple=False),
                    html.Button("Export Project ZIP", id="export-project", n_clicks=0),
                    dcc.Download(id="download-project-zip"),
                    html.Div(id="import-status"),
                ],
                style=card_style(),
            ),
        ]
    )

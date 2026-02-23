from __future__ import annotations

from dash import dcc, html

from app.theme import page_style


def app_layout(projects, current_project):
    return html.Div(
        [
            dcc.Store(id="active-project", data=current_project),
            dcc.Tabs(
                id="page-tabs",
                value="projects",
                children=[
                    dcc.Tab(label="Projects", value="projects"),
                    dcc.Tab(label="Data Editor", value="data"),
                    dcc.Tab(label="Weights", value="weights"),
                    dcc.Tab(label="Visualizations", value="viz"),
                ],
            ),
            html.Div(id="page-content"),
        ],
        style=page_style(),
    )

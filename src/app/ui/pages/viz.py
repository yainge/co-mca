from __future__ import annotations

from dash import dcc, html

from app.theme import card_style


def layout(countries: list[str], profiles: list[str]):
    return html.Div(
        [
            html.Div(
                [
                    html.H3("Visualizations"),
                    dcc.Dropdown(id="viz-countries", options=countries, value=countries[:2], multi=True),
                    dcc.Dropdown(id="viz-category", options=["all"], value="all", clearable=False),
                    dcc.RadioItems(
                        id="viz-value-mode",
                        options=[{"label": "Normalized", "value": "normalized"}, {"label": "Raw", "value": "raw"}],
                        value="normalized",
                        inline=True,
                    ),
                    dcc.Dropdown(id="viz-profile", options=profiles, value=profiles[0], clearable=False),
                    html.Button("Export Snapshot", id="export-snapshot", n_clicks=0),
                    dcc.Download(id="download-snapshot"),
                    html.Div(id="viz-status"),
                ],
                style=card_style(),
            ),
            dcc.Graph(id="category-bars"),
            dcc.Graph(id="category-radar"),
            dcc.Graph(id="sub-heatmap"),
            dcc.Graph(id="parallel-coords"),
        ]
    )

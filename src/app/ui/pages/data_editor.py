from __future__ import annotations

from dash import dash_table, dcc, html

from app.theme import card_style


def layout(df):
    return html.Div(
        [
            html.Div(
                [
                    html.H3("Data Editor"),
                    dcc.Input(id="new-country", placeholder="Add country"),
                    html.Button("Add Country", id="add-country", n_clicks=0),
                    html.Button("Save Observations", id="save-observations", n_clicks=0),
                    html.Div(id="data-save-status"),
                ],
                style=card_style(),
            ),
            dash_table.DataTable(
                id="observations-table",
                data=df.to_dict("records"),
                columns=[
                    {"name": c, "id": c, "editable": c in {"raw_value", "unit", "source_urls", "notes"}}
                    for c in df.columns
                ],
                page_size=15,
                editable=True,
                filter_action="native",
            ),
        ]
    )

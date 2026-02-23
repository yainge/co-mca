from __future__ import annotations

from dash import dash_table, dcc, html

from app.theme import card_style


def layout(weights_df):
    profiles = sorted(weights_df["profile_name"].unique().tolist()) if not weights_df.empty else ["default"]
    return html.Div(
        [
            html.Div(
                [
                    html.H3("Weights"),
                    dcc.Dropdown(id="profile-selector", options=profiles, value=profiles[0], clearable=False),
                    dcc.Input(id="new-profile", placeholder="new profile"),
                    html.Button("Create Profile", id="create-profile", n_clicks=0),
                    html.Button("Save Weights", id="save-weights", n_clicks=0),
                    html.Div(id="weights-status"),
                ],
                style=card_style(),
            ),
            dash_table.DataTable(
                id="weights-table",
                data=weights_df.to_dict("records"),
                columns=[{"name": c, "id": c, "editable": c == "weight_value"} for c in weights_df.columns],
                editable=True,
                filter_action="native",
                page_size=15,
            ),
        ]
    )

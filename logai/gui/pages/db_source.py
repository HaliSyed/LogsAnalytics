import dash_bootstrap_components as dbc
from dash import html, dcc


def layout():
    return dbc.Container(
        [
            html.H3("Database Source"),
            html.P("Select a DB profile, load tables/collections, and define log column mappings."),
            dbc.Row(
                [
                    dbc.Col(
                        [
                            dbc.Button("Refresh Profiles", id="dbsrc-refresh-profiles", className="mb-2", color="secondary"),
                            dcc.Dropdown(id="dbsrc-profile", options=[], placeholder="Select profile"),
                            dbc.Button("Load Tables/Collections", id="dbsrc-load-tables", className="mt-2", color="info"),
                            html.Br(),
                            dcc.Dropdown(id="dbsrc-table", options=[], placeholder="Select table/collection"),
                            html.Div(id="dbsrc-status", className="mt-2"),
                        ],
                        md=4,
                    ),
                    dbc.Col(
                        [
                            html.H5("Mapping"),
                            html.Div(id="dbsrc-schema-hint", className="text-muted small mb-2"),
                            html.Label("Timestamp column/path"),
                            dcc.Dropdown(id="dbsrc-ts", options=[]),
                            html.Label("Message column/path"),
                            dcc.Dropdown(id="dbsrc-msg", options=[]),
                            html.Label("Severity column/path (optional)"),
                            dcc.Dropdown(id="dbsrc-sev", options=[], clearable=True),
                            html.Label("Metadata columns/paths"),
                            dcc.Dropdown(id="dbsrc-meta", options=[], multi=True),
                            dbc.Button("Save Mapping", id="dbsrc-save-mapping", color="primary", className="mt-3"),
                            html.Div(id="dbsrc-save-status", className="mt-2"),
                        ],
                        md=8,
                    ),
                ]
            ),
        ],
        fluid=True,
    )

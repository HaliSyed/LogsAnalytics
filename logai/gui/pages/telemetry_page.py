import dash_bootstrap_components as dbc
from dash import html, dcc


def layout():
    return dbc.Container(
        [
            html.Div(
                [
                    html.Div("Telemetry Parser", className="logai-pill mb-2"),
                    html.H2("Teltonika / Ruptela / AVL Parser"),
                    html.P(
                        "Parse telemetry files or raw AVL hex payloads. Select a file to sample/split by protocol, or paste hex below.",
                        className="logai-muted",
                    ),
                ],
                className="mb-3",
            ),
            dbc.Card(
                className="logai-card mb-3",
                children=dbc.CardBody(
                    [
                        html.Label("Telemetry file"),
                        dcc.Dropdown(id="telemetry-file-select", options=[], value=None),
                        html.Button(
                            "Refresh files",
                            id="telemetry-refresh",
                            n_clicks=0,
                            className="logai-button secondary mt-2",
                        ),
                        html.Button(
                            "Validate file (sample top lines)",
                            id="telemetry-parse-btn",
                            n_clicks=0,
                            className="logai-button mt-2 ms-2",
                        ),
                        html.Button(
                            "Split file into Teltonika/Ruptela JSONL",
                            id="telemetry-split-btn",
                            n_clicks=0,
                            className="logai-button secondary mt-2 ms-2",
                        ),
                        html.Label("Filter by status", className="mt-2"),
                        dcc.Dropdown(
                            id="telemetry-status-filter",
                            options=[
                                {"label": "All", "value": "all"},
                                {"label": "Decoded", "value": "decoded"},
                                {"label": "Errors", "value": "errors"},
                                {"label": "Invalid JSON", "value": "invalid_json"},
                                {"label": "Invalid Hex", "value": "invalid_hex"},
                                {"label": "Missing Fields", "value": "missing_fields"},
                                {"label": "Unknown Protocol", "value": "unknown_protocol"},
                                {"label": "Decoder Error", "value": "decoder_error"},
                            ],
                            value="all",
                        ),
                        html.Div(id="telemetry-split-status", className="mt-2"),
                        html.Div(id="telemetry-parse-summary", className="mt-2"),
                        html.Div(id="telemetry-parse-table", className="mt-2"),
                    ]
                ),
            ),
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    [
                        html.Label("Paste AVL hex payload"),
                        dcc.Textarea(
                            id="avl-hex-input",
                            style={"width": "100%", "height": "140px"},
                            placeholder="Paste Codec8/8E hex or Ruptela hex packet here",
                        ),
                        html.Br(),
                        html.Button(
                            "Parse telemetry hex",
                            id="avl-parse-btn",
                            n_clicks=0,
                            className="logai-button mt-2",
                        ),
                        html.Div(id="avl-parse-output", className="mt-2"),
                    ]
                ),
            ),
        ],
        fluid=True,
        className="py-3",
    )

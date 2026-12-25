import dash_bootstrap_components as dbc
from dash import html, dcc
import os

DEFAULT_FOLDER = os.environ.get("LOGAI_DATA_DIR", os.path.join(os.path.expanduser("~"), "logai-data", "testlogs"))


layout = dbc.Container(
    [
        html.H3("Log Source Configuration"),
        html.P(
            "Point to a folder of ASCII log files (e.g., dmesg, engine telemetry, RabbitMQ). "
            "Select files, detect their type from the first few lines, and tag them with an application name."
        ),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.Label("Folder path"),
                        dbc.Input(
                            id="log-folder-input",
                            type="text",
                            value=DEFAULT_FOLDER,
                            placeholder="Folder containing log files",
                        ),
                        html.Div(id="log-folder-status", className="text-muted"),
                        html.Br(),
                        html.Label("Files in folder"),
                        dcc.Checklist(
                            id="log-file-checklist",
                            options=[],
                            value=[],
                            className="mb-2",
                        ),
                        dbc.Button(
                            "Rescan folder",
                            id="scan-folder-btn",
                            color="primary",
                            n_clicks=0,
                            className="me-2",
                        ),
                        html.Br(),
                        html.Br(),
                        html.Label("Application tag (optional)"),
                        dbc.Input(
                            id="log-app-tag",
                            type="text",
                            placeholder="e.g., CoreVM, Messaging, Telemetry",
                        ),
                        html.Br(),
                        html.Label("Lines to inspect from top of file"),
                        dcc.Slider(
                            id="log-sample-lines",
                            min=5,
                            max=50,
                            step=5,
                            value=20,
                            marks={5: "5", 20: "20", 50: "50"},
                        ),
                        html.Br(),
                        dbc.Button(
                            "Detect log types",
                            id="detect-log-types-btn",
                            color="secondary",
                            n_clicks=0,
                        ),
                    ],
                    md=4,
                ),
                dbc.Col(
                    [
                        html.H5("Detection results"),
                        html.Div(
                            id="log-detection-table",
                            className="mt-2",
                        ),
                    ],
                    md=8,
                ),
            ]
        ),
    ],
    fluid=True,
)

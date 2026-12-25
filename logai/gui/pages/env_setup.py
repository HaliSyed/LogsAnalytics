import os
import dash_bootstrap_components as dbc
from dash import html, dcc

DEFAULT_NLTK_DATA = "/tmp/nltk_data"
DEFAULT_LOG_SAVE = os.environ.get("LOGAI_LOG_SAVE_DIR", "/tmp/logai_logs")
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DEFAULT_SCRIPT_PATH = os.environ.get("LOGAI_SCRIPT_DIR", os.path.join(_REPO_ROOT, "scripts", "osscripts"))
DEFAULT_BROWSE_PATH = os.environ.get("LOGAI_BROWSE_DIR", os.path.join(os.path.expanduser("~"), "logai-data", "testlogs"))

_layout_container = dbc.Container(
    [
        html.H3("Environment Setup"),
        html.P(
            "Download required NLTK resources (punkt / punkt_tab) from inside the app. "
            "Set where NLTK data should live, then click Download."
        ),
        
        # Database Connections Section
        html.H4("Database Connections"),
        html.P("Create and manage connections to your databases for log ingestion."),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.Label("Connection Name"),
                        dbc.Input(
                            id="db-conn-name",
                            type="text",
                            placeholder="e.g., Production Postgres",
                        ),
                        html.Label("Database Type", className="mt-3"),
                        dcc.Dropdown(
                            id="db-conn-type",
                            options=[
                                {"label": "PostgreSQL", "value": "postgres"},
                                {"label": "MySQL", "value": "mysql"},
                                {"label": "MongoDB", "value": "mongo"},
                                {"label": "Cassandra", "value": "cassandra"},
                            ],
                            placeholder="Select database type",
                        ),
                        html.Label("Host", className="mt-3"),
                        dbc.Input(
                            id="db-conn-host",
                            type="text",
                            placeholder="localhost",
                        ),
                        html.Label("Port", className="mt-3"),
                        dbc.Input(
                            id="db-conn-port",
                            type="number",
                            placeholder="5432",
                        ),
                        html.Label("Database Name", className="mt-3"),
                        dbc.Input(
                            id="db-conn-dbname",
                            type="text",
                            placeholder="logs_db",
                        ),
                        html.Label("Username", className="mt-3"),
                        dbc.Input(
                            id="db-conn-user",
                            type="text",
                            placeholder="admin",
                        ),
                        html.Label("Password", className="mt-3"),
                        dbc.Input(
                            id="db-conn-password",
                            type="password",
                            placeholder="••••••••",
                        ),
                        dbc.Button(
                            "Test Connection",
                            id="db-test-btn",
                            color="info",
                            className="mt-3 me-2",
                        ),
                        dbc.Button(
                            "Save Connection",
                            id="db-save-btn",
                            color="success",
                            className="mt-3",
                        ),
                    ],
                    md=5,
                ),
                dbc.Col(
                    [
                        html.H5("Saved Connections"),
                        html.Div(id="db-connections-list", children=[
                            html.P("No connections yet", className="text-muted")
                        ]),
                        html.Hr(),
                        html.H5("Connection Status"),
                        html.Div(id="db-conn-status", className="mt-2"),
                    ],
                    md=7,
                ),
            ]
        ),
        html.Hr(),
        
        # NLTK Resources Section
        html.H4("NLTK Resources"),
        html.P(
            "Download required NLTK resources (punkt / punkt_tab) for text processing."
        ),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.Label("NLTK data directory"),
                        dbc.Input(
                            id="nltk-data-dir",
                            type="text",
                            value=DEFAULT_NLTK_DATA,
                            placeholder="Writable folder for NLTK data",
                        ),
                        html.Div(
                            "Directory will be created if missing.",
                            className="text-muted",
                        ),
                        html.Br(),
                        html.Label("Resources to download"),
                        dcc.Checklist(
                            id="nltk-resources",
                            options=[
                                {"label": "punkt", "value": "punkt"},
                                {"label": "punkt_tab", "value": "punkt_tab"},
                            ],
                            value=["punkt", "punkt_tab"],
                        ),
                        html.Br(),
                        dbc.Button(
                            "Download resources",
                            id="download-nltk-btn",
                            color="primary",
                            n_clicks=0,
                        ),
                    ],
                    md=4,
                ),
                dbc.Col(
                    [
                        html.H5("Status"),
                        html.Div(id="nltk-download-status", className="mt-2"),
                    ],
                    md=8,
                ),
            ]
        ),
        html.Hr(),
        html.H4("Paths & Locations"),
        html.P("Configure where logs are saved, scripts are located, and default log-browsing roots."),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.Label("Log save directory"),
                        dbc.Input(
                            id="path-log-save",
                            type="text",
                            value=DEFAULT_LOG_SAVE,
                            placeholder="Folder to store generated logs",
                        ),
                        html.Br(),
                        html.Label("Scripts directory"),
                        dbc.Input(
                            id="path-scripts",
                            type="text",
                            value=DEFAULT_SCRIPT_PATH,
                            placeholder="Folder containing OS scripts",
                        ),
                        html.Br(),
                        html.Label("Log browsing base directory"),
                        dbc.Input(
                            id="path-log-browse",
                            type="text",
                            value=DEFAULT_BROWSE_PATH,
                            placeholder="Default folder when browsing logs",
                        ),
                        html.Br(),
                        dbc.Button(
                            "Save path configuration",
                            id="path-config-btn",
                            color="secondary",
                            n_clicks=0,
                        ),
                    ],
                    md=5,
                ),
                dbc.Col(
                    [
                        html.H5("Path config status"),
                        html.Div(id="path-config-status", className="mt-2"),
                    ],
                    md=7,
                ),
            ]
        ),
    ],
    fluid=True,
)


def layout():
    return _layout_container

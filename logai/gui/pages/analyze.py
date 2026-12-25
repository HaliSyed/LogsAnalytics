import dash_bootstrap_components as dbc
from dash import html, dcc

from logai.gui.pages.layouts import kpi_card
from logai.gui.pages import pattern as pattern_page
from logai.gui.pages import clustering as clustering_page
from logai.gui.pages import anomaly_detection as anomaly_page


def layout():
    return dbc.Container(
        [
            html.Div(
                [
                    html.Div("Analyze Logs", className="logai-pill mb-2"),
                    html.H2("Unified Analysis Workspace"),
                    html.P(
                        "Select your log type, review KPIs, and dive into anomalies, patterns, clusters, and timeline views.",
                        className="logai-muted",
                    ),
                ],
                className="mb-3",
            ),
            dbc.Row(
                [
                    dbc.Col(kpi_card("Total Events", "—", pill="Overview"), md=3),
                    dbc.Col(kpi_card("Anomalies", "—", pill="Health"), md=3),
                    dbc.Col(
                        kpi_card("Unique Patterns", "—", pill="Patterns"),
                        md=3,
                    ),
                    dbc.Col(kpi_card("Time Range", "—", pill="Window"), md=3),
                ],
                className="g-3 mb-4",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            className="logai-card",
                            children=dbc.CardBody(
                                [
                                    html.H5("LogAI Insights"),
                                    html.Ul(
                                        className="logai-muted",
                                        children=[
                                            html.Li(
                                                "Unusual spike in ERROR events between 11:02–11:07 (placeholder)."
                                            ),
                                            html.Li(
                                                "New log pattern detected vs. last run (placeholder)."
                                            ),
                                            html.Li(
                                                "Cluster drift detected on node group A (placeholder)."
                                            ),
                                        ],
                                    ),
                                ]
                            ),
                        ),
                        md=4,
                    ),
                    dbc.Col(
                        dbc.Card(
                            className="logai-card",
                            children=dbc.CardBody(
                                [
                                    html.H5("Workspace"),
                                    html.P(
                                        "Pick a tab to run summarization, clustering, or anomaly detection.",
                                        className="logai-muted",
                                    ),
                                    dcc.Tabs(
                                        id="analyze-tabs",
                                        value="pattern",
                                        children=[
                                            dcc.Tab(
                                                label="Overview / Summarization",
                                                value="pattern",
                                                style={"backgroundColor": "#1f2937", "color": "#ffffff"},
                                                selected_style={"backgroundColor": "#ffffff", "color": "#0d1117"},
                                            ),
                                            dcc.Tab(
                                                label="Clustering",
                                                value="clustering",
                                                style={"backgroundColor": "#1f2937", "color": "#ffffff"},
                                                selected_style={"backgroundColor": "#ffffff", "color": "#0d1117"},
                                            ),
                                            dcc.Tab(
                                                label="Anomalies",
                                                value="anomaly",
                                                style={"backgroundColor": "#1f2937", "color": "#ffffff"},
                                                selected_style={"backgroundColor": "#ffffff", "color": "#0d1117"},
                                            ),
                                            dcc.Tab(
                                                label="Telemetry Parser",
                                                value="telemetry",
                                                style={"backgroundColor": "#1f2937", "color": "#ffffff"},
                                                selected_style={"backgroundColor": "#ffffff", "color": "#0d1117"},
                                            ),
                                            dcc.Tab(
                                                label="OS Logs",
                                                value="oslogs",
                                                style={"backgroundColor": "#1f2937", "color": "#ffffff"},
                                                selected_style={"backgroundColor": "#ffffff", "color": "#0d1117"},
                                            ),
                                            dcc.Tab(
                                                label="Live Script Monitor",
                                                value="osscripts",
                                                style={"backgroundColor": "#1f2937", "color": "#ffffff"},
                                                selected_style={"backgroundColor": "#ffffff", "color": "#0d1117"},
                                            ),
                                        ],
                                        className="logai-tab-container",
                                    ),
                                    html.Div(id="analyze-tab-content", className="mt-3"),
                                ]
                            ),
                        ),
                        md=8,
                    ),
                ],
                className="g-3",
            ),
        ],
        fluid=True,
        className="py-3",
    )

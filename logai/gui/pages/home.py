import dash_bootstrap_components as dbc
from dash import html

from logai.gui.pages.layouts import page_section


layout = html.Div(
    [
        html.Div(
            className="logai-hero",
            children=dbc.Container(
                [
                    dbc.Row(
                        [
                            dbc.Col(
                                [
                                    html.Div("LogAI", className="logai-pill mb-2"),
                                    html.H1(
                                        "LogAI – AI-Powered Log Intelligence for OS and Telemetry"
                                    ),
                                    html.P(
                                        "Transform raw logs and telemetry streams into actionable intelligence, anomalies, and root-cause insights.",
                                        className="logai-muted",
                                    ),
                                    html.Div(
                                        [
                                            dbc.Button(
                                                "Start Analyzing Logs",
                                                color="info",
                                                className="me-3",
                                                href="/analyze",
                                            ),
                                            dbc.Button(
                                                "View How It Works",
                                                outline=True,
                                                color="secondary",
                                                href="/how-it-works",
                                            ),
                                        ],
                                        className="mt-3",
                                    ),
                                ],
                                md=6,
                            ),
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card",
                                    children=dbc.CardBody(
                                        [
                                            html.Div(
                                                "AI Dashboard Preview",
                                                className="logai-muted mb-3",
                                            ),
                                            html.Div(
                                                className="logai-card",
                                                style={"height": "240px"},
                                                children=[
                                                    html.Div(
                                                        "Anomaly markers • Pattern drift • Log bursts",
                                                        className="logai-muted small",
                                                    )
                                                ],
                                            ),
                                        ]
                                    ),
                                ),
                                md=6,
                            ),
                        ],
                        align="center",
                    )
                ]
            ),
        ),
        dbc.Container(
            [
                page_section(
                    "Who is it for?",
                    dbc.Row(
                        [
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H4("SRE & DevOps Teams"),
                                            html.P(
                                                "Correlate logs across systems, surface anomalies quickly, and shrink MTTR with guided insights.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=4,
                            ),
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H4("Data & Platform Engineers"),
                                            html.P(
                                                "Detect schema, normalize fields, and build high-quality features for downstream intelligence.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=4,
                            ),
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H4("Security & Telemetry Teams"),
                                            html.P(
                                                "Monitor fleets and devices, run anomaly detection, and score health across environments.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=4,
                            ),
                        ],
                        className="g-3",
                    ),
                ),
                page_section(
                    "Key Outcomes",
                    dbc.Row(
                        [
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H5("Faster Root Cause Analysis"),
                                            html.P(
                                                "Trace failures across services with timelines, clusters, and anomaly overlays.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=3,
                            ),
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H5(
                                                "Unified Intelligence Across HDFS, BGL, Telemetry & App Logs"
                                            ),
                                            html.P(
                                                "Normalize diverse sources into a single intelligence engine.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=3,
                            ),
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H5("Embeddable Insights & APIs"),
                                            html.P(
                                                "Surface alerts and insights via APIs and downstream tooling.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=3,
                            ),
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H5("AI-Driven Anomaly Detection & Clustering"),
                                            html.P(
                                                "Use statistical, ML, and deep models to detect drift and rare behavior.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=3,
                            ),
                        ],
                        className="g-3",
                    ),
                ),
                page_section(
                    "Product Pillars",
                    dbc.Row(
                        [
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H5("Multi-Source Ingestion"),
                                            html.P(
                                                "Bring logs from files, brokers, agents, and telemetry streams.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=3,
                            ),
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H5("Log Intelligence Engine"),
                                            html.P(
                                                "Parsing, vectorization, clustering, and anomaly detection in one place.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=3,
                            ),
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H5("Correlation & RCA"),
                                            html.P(
                                                "Connect signals across services and timelines to narrow root cause.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=3,
                            ),
                            dbc.Col(
                                dbc.Card(
                                    className="logai-card h-100",
                                    children=dbc.CardBody(
                                        [
                                            html.H5("Explainable Insights"),
                                            html.P(
                                                "Highlight the patterns and attributes driving anomalies or drift.",
                                                className="logai-muted",
                                            ),
                                        ]
                                    ),
                                ),
                                md=3,
                            ),
                        ],
                        className="g-3",
                    ),
                ),
                page_section(
                    "Built on Open Source, Extended by Experts",
                    dbc.Card(
                        className="logai-card",
                        children=dbc.CardBody(
                            [
                                html.P(
                                    "LogAI builds on the original open-source work created by its maintainers and community. "
                                    "This productized version and telemetry extensions are developed and architected by Haider Ali Syed, building on that foundation.",
                                    className="logai-muted",
                                )
                            ]
                        ),
                    ),
                ),
                html.Div(
                    className="logai-footer",
                    children=[
                        html.Span("LogAI – Autonomous Log Intelligence"),
                        html.Br(),
                        html.Span("Extended & Productized by Haider Ali Syed"),
                        html.Div(
                            [
                                html.A("About", href="/about", className="me-3"),
                                html.A("Docs", href="/api-docs", className="me-3"),
                                html.A("GitHub", href="#", className="me-3"),
                                html.A("Privacy / Terms", href="#"),
                            ],
                            className="mt-2",
                        ),
                    ],
                ),
            ],
            fluid=True,
            className="py-4",
        ),
    ]
)

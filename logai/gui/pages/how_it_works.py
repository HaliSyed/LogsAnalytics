import dash_bootstrap_components as dbc
from dash import html

from logai.gui.pages.layouts import page_section


steps = [
    ("Ingest", "Upload log files or stream from message brokers/agents."),
    ("Detect & Parse", "Automatically detect structure, timestamps, and key fields or use templates for known formats like HDFS and BGL."),
    ("Enrich & Normalize", "Normalize fields, enrich with host/cluster context, and prep for intelligence."),
    ("Vectorize & Analyze", "Convert events into vectors and apply clustering, anomaly detection, and temporal analysis."),
    ("Correlate & Explain", "Group similar events and sequences, surface root-cause candidates, overlay timelines."),
    ("Visualize & Act", "Dashboards, alerts, and APIs feed into your workflows."),
]


layout = dbc.Container(
    [
        page_section(
            "How It Works",
            html.P(
                "LogAI ingests raw logs and telemetry from diverse systems (HDFS, BGL, Health, Teltonika/Ruptela/AVL telemetry, RabbitMQ, Cassandra, and more), automatically detects structure, builds intelligence features, and surfaces anomalies, patterns, and root causes via a unified UI and APIs.",
                className="logai-muted",
            ),
        ),
        page_section(
            "Step-by-Step Flow",
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            className="logai-card h-100",
                            children=dbc.CardBody(
                                [
                                    html.H5(title),
                                    html.P(desc, className="logai-muted"),
                                ]
                            ),
                        ),
                        md=4,
                    )
                    for (title, desc) in steps
                ],
                className="g-3",
            ),
        ),
        page_section(
            "Pipeline Snapshot",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.Pre(
                        """
Sources  -->  Ingestion  -->  Intelligence  -->  Storage  -->  UI
files/brokers    parse/tokenize    vectorize/analyze    hot/cold    dashboards/APIs
""",
                        className="text-white",
                    )
                ),
            ),
        ),
        page_section(
            "Get Started",
            dbc.ButtonGroup(
                [
                    dbc.Button("Start Analyzing Logs", color="info", href="/analyze"),
                    dbc.Button(
                        "See Supported Data Types",
                        outline=True,
                        color="secondary",
                        href="/data-types",
                    ),
                ]
            ),
        ),
    ],
    fluid=True,
    className="py-4",
)

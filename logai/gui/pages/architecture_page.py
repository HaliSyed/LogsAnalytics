import dash_bootstrap_components as dbc
from dash import html

from logai.gui.pages.layouts import page_section


architecture_diagram = """
Sources --> Ingestion --> Intelligence --> Storage --> UI
   |            |            |              |        |
devices/logs  agents    parse/vectorize   hot/cold  dashboards
              brokers   anomaly/cluster    stores   APIs
"""


layout = dbc.Container(
    [
        page_section(
            "Architecture Overview",
            html.P(
                "LogAI consists of an ingestion layer for logs and telemetry, an intelligence layer for parsing, feature extraction and anomaly detection, a storage layer for hot/cold data, and a presentation layer for dashboards and APIs.",
                className="logai-muted",
            ),
        ),
        page_section(
            "ASCII Diagram",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(html.Pre(architecture_diagram, className="text-white")),
            ),
        ),
        page_section(
            "Multi-Layer Architecture",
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
                    for title, desc in [
                        ("Device / Log Sources", "Hosts, services, brokers, telemetry devices."),
                        ("Ingestion Layer", "File loaders, agents, and streaming connectors."),
                        ("Processing & Intelligence", "Parsing, feature extraction, clustering, anomaly detection."),
                        ("Storage Layer", "Hot/cold paths for timelines and aggregated insights."),
                        ("Presentation Layer", "Dashboards, APIs, and embeddable widgets."),
                        ("Ops & Governance", "Deployment, scaling, retention, access."),
                    ]
                ],
                className="g-3",
            ),
        ),
        page_section(
            "Telemetry Tie-In",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.P(
                        "LogAI can power an AVL Telemetry Intelligence platform: ingest Teltonika/Ruptela or other device streams, normalize events, and apply LogAI’s clustering/anomaly models. See internal telemetry strategy docs for details.",
                        className="logai-muted",
                    )
                ),
            ),
        ),
        page_section(
            "Deployment Considerations",
            html.Ul(
                className="logai-muted",
                children=[
                    html.Li("Horizontally scale ingestion and intelligence services."),
                    html.Li("Partition time-series data for throughput."),
                    html.Li("Optional brokers (RabbitMQ/Kafka) for streaming ingest."),
                    html.Li("Multi-tenant support where required."),
                ],
            ),
        ),
    ],
    fluid=True,
    className="py-4",
)

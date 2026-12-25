import dash_bootstrap_components as dbc
from dash import html

from logai.gui.pages.layouts import page_section


data_types = [
    (
        "Big Data & Storage",
        "HDFS NameNode/DataNode logs, YARN, Hadoop ecosystem logs.",
        "Supported (templates available)",
    ),
    (
        "System & Infrastructure",
        "Linux syslog, kernel logs, application logs, CPU/memory/disk metrics.",
        "Supported",
    ),
    (
        "BGL & Platform Logs",
        "Structure-aware parsing for BGL style logs.",
        "Supported",
    ),
    (
        "Telemetry & IoT",
        "Device and sensor streams, AVL telemetry extensions per strategy.",
        "Planned/Partial",
    ),
    (
        "Business & Application Logs",
        "JSON event logs, microservices events, domain events.",
        "Planned",
    ),
    (
        "Security & Audit",
        "Firewall logs, auth logs, audit trails.",
        "Planned",
    ),
]


layout = dbc.Container(
    [
        page_section(
            "Data Types",
            html.P(
                "LogAI is log-type agnostic with specialized support where it matters most.",
                className="logai-muted",
            ),
        ),
        page_section(
            "Coverage",
            dbc.Table(
                [
                    html.Thead(
                        html.Tr(
                            [
                                html.Th("Category"),
                                html.Th("Examples"),
                                html.Th("Status"),
                            ]
                        )
                    ),
                    html.Tbody(
                        [
                            html.Tr(
                                [
                                    html.Td(name),
                                    html.Td(desc, className="logai-muted"),
                                    html.Td(status),
                                ]
                            )
                            for (name, desc, status) in data_types
                        ]
                    ),
                ],
                bordered=False,
                hover=True,
                striped=False,
                className="table-dark",
            ),
        ),
        page_section(
            "Custom Parsers",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.P(
                        "Upload sample logs, define parsing templates, or let AI learn patterns. Extend LogAI to your domain quickly.",
                        className="logai-muted",
                    )
                ),
            ),
        ),
        page_section(
            "Jump to Analysis",
            dbc.ButtonGroup(
                [
                    dbc.Button("Analyze HDFS Logs", color="info", href="/analyze"),
                    dbc.Button("Analyze BGL Logs", outline=True, color="secondary", href="/analyze"),
                    dbc.Button("Analyze Health Logs", outline=True, color="secondary", href="/analyze"),
                ]
            ),
        ),
    ],
    fluid=True,
    className="py-4",
)

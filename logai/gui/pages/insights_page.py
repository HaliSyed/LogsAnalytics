import dash_bootstrap_components as dbc
from dash import html

from logai.gui.pages.layouts import page_section


sample_runs = [
    {
        "title": "HDFS cluster – 2025-11-20 analysis",
        "anomalies": "5 anomalies; spike 11:02–11:07; new pattern detected",
    },
    {
        "title": "BGL logs – weekly rollup",
        "anomalies": "2 recurring warnings; cluster drift noted",
    },
    {
        "title": "Telemetry snapshot",
        "anomalies": "Unusual sensor jitter on engine-04; resolved",
    },
]


layout = dbc.Container(
    [
        page_section(
            "Insights",
            html.P(
                "Summaries across analysis runs. Placeholders for correlation, recurring anomalies, and weekly reports.",
                className="logai-muted",
            ),
        ),
        page_section(
            "Recent Runs",
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            className="logai-card h-100",
                            children=dbc.CardBody(
                                [
                                    html.H4(run["title"]),
                                    html.P(run["anomalies"], className="logai-muted"),
                                ]
                            ),
                        ),
                        md=4,
                    )
                    for run in sample_runs
                ],
                className="g-3",
            ),
        ),
        page_section(
            "Planned Sections",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.Ul(
                        className="logai-muted",
                        children=[
                            html.Li("Cross-log correlation"),
                            html.Li("Recurring anomalies"),
                            html.Li("Weekly report"),
                        ],
                    )
                ),
            ),
        ),
    ],
    fluid=True,
    className="py-4",
)

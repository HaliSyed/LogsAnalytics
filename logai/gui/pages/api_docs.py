import dash_bootstrap_components as dbc
from dash import html

from logai.gui.pages.layouts import page_section


layout = dbc.Container(
    [
        page_section(
            "API & Docs",
            html.P(
                "Developer-focused view. Endpoints are illustrative; full OpenAPI coming soon.",
                className="logai-muted",
            ),
        ),
        page_section(
            "Philosophy",
            html.P(
                "Analyze via POST, fetch results via GET. Keep responses small with pagination and filtering.",
                className="logai-muted",
            ),
        ),
        page_section(
            "Example: POST /api/analyze",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.Pre(
                        """POST /api/analyze
{
  "dataset": "hdfs",
  "files": ["namenode.log"],
  "tasks": ["pattern", "anomaly"]
}""",
                        className="text-white",
                    )
                ),
            ),
        ),
        page_section(
            "Example: GET /api/anomalies",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.Pre(
                        """GET /api/anomalies?dataset=hdfs&limit=20
{
  "items": [
    {"ts": "2025-11-20T11:04:00Z", "severity": "high", "summary": "Spike on node nn-02"}
  ]
}""",
                        className="text-white",
                    )
                ),
            ),
        ),
        page_section(
            "Note",
            html.P(
                "Full OpenAPI/Swagger documentation coming soon.",
                className="logai-muted",
            ),
        ),
    ],
    fluid=True,
    className="py-4",
)

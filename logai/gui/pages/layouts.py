#
# Shared layout helpers for the LogAI Dash UI.
#
import dash_bootstrap_components as dbc
from dash import html


NAV_LINKS = [
    ("Home", "/"),
    ("How It Works", "/how-it-works"),
    ("Features", "/features"),
    ("Data Types", "/data-types"),
    ("Architecture", "/architecture"),
    ("AVL Strategy", "/avl-strategy"),
    ("Analyze Logs", "/analyze"),
    ("DB Source", "/db-source"),
    ("Telemetry Parser", "/telemetry"),
    ("Insights", "/insights"),
    ("API & Docs", "/api-docs"),
    ("About", "/about"),
    ("Source Config", "/config"),
    ("Env Setup", "/env"),
]


def navbar(active_path: str = "/"):
    return html.Div(
        className="d-flex align-items-center justify-content-between logai-nav",
        children=[
            html.Div(
                [
                    html.Span("LogAI", className="fw-bold text-white", style={"fontSize": "20px"}),
                    html.Span(
                        "  | AI-Powered Log Intelligence for OS and Telemetry",
                        className="ms-2",
                        style={"color": "var(--text)"},
                    ),
                ]
            ),
            html.Div(
                [
                    dbc.Nav(
                        [
                            dbc.NavLink(
                                label,
                                href=href,
                                active=active_path == href,
                                className="text-white",
                            )
                            for (label, href) in NAV_LINKS
                        ],
                        pills=False,
                        navbar=True,
                    )
                ],
                className="d-none d-md-block",
            ),
        ],
    )


def page_section(title: str, children, subtitle: str = None):
    return html.Div(
        className="logai-section",
        children=[
            html.H2(title),
            html.P(subtitle, className="logai-muted") if subtitle else None,
            children,
        ],
    )


def kpi_card(title: str, value: str, pill: str = None):
    return dbc.Card(
        className="logai-card h-100",
        children=dbc.CardBody(
            [
                html.Div(pill, className="logai-pill mb-2") if pill else None,
                html.Div(title, className="logai-muted"),
                html.Div(value, className="logai-kpi"),
            ]
        ),
    )

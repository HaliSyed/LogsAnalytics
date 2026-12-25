import dash_bootstrap_components as dbc
from dash import html

from logai.gui.pages.layouts import page_section


layout = dbc.Container(
    [
        page_section(
            "About LogAI",
            html.P(
                "LogAI was originally developed and open-sourced by its creators and community as a log analysis and AI framework. This productized version – including the multi-log telemetry experience and new UI flows – has been designed and extended by Haider Ali Syed.",
                className="logai-muted",
            ),
        ),
        page_section(
            "About Haider Ali Syed",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    [
                        html.H4("Haider Ali Syed", style={"color": "var(--text)"}),
                        html.P(
                            "Lead Technology, Enterprise Architect | Agile, AI, Data, ICT, Cloud, IoT, Blockchain, Smart Cities, Evangelist, Mentor, Innovator. Running two AI newsletters.",
                            style={"color": "var(--text)"},
                        ),
                        html.Div(
                            [
                                dbc.Button(
                                    "LinkedIn",
                                    color="info",
                                    href="https://www.linkedin.com/in/haideralisyed/",
                                    target="_blank",
                                    className="me-2",
                                ),
                                dbc.Button(
                                    "GitHub (HaliSyed)",
                                    outline=True,
                                    color="secondary",
                                    href="https://github.com/HaliSyed",
                                    target="_blank",
                                    className="me-2",
                                ),
                                dbc.Button(
                                    "AI Newsletter",
                                    outline=True,
                                    color="secondary",
                                    href="https://www.linkedin.com/analytics/newsletter/urn:li:fsd_contentSeries:7155837605530480640/",
                                    target="_blank",
                                ),
                            ]
                        ),
                        html.Br(),
                        html.Div(
                            "Built on Plotly/Dash and the original LogAI open-source repository.",
                            style={"color": "var(--text)"},
                        ),
                        html.Br(),
                        html.Img(
                            src="/assets/haider.jpg",
                            style={"maxWidth": "220px", "borderRadius": "12px", "border": "1px solid var(--border)"},
                            alt="Haider Ali Syed",
                        ),
                    ]
                ),
            ),
        ),
        page_section(
            "Credits & Thanks",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.P(
                        "Special thanks to the original LogAI creators and the open-source community whose work laid the foundation for this product. This application is an opinionated, productized layer built on top of that foundation.",
                        className="logai-muted",
                    )
                ),
            ),
        ),
    ],
    fluid=True,
    className="py-4",
)

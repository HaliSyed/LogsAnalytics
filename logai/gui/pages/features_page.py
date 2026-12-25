import dash_bootstrap_components as dbc
from dash import html

from logai.gui.pages.layouts import page_section


def feature_cards(items):
    return dbc.Row(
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
                md=3,
            )
            for (title, desc) in items
        ],
        className="g-3",
    )


layout = dbc.Container(
    [
        page_section(
            "Features",
            html.P(
                "Product capabilities across core, advanced, and enterprise tiers.",
                className="logai-muted",
            ),
        ),
        page_section(
            "Core Features (Phase 1)",
            feature_cards(
                [
                    ("Unified Log Parsing", "Structure-aware parsing with templates and detection."),
                    ("Anomaly & Outlier Detection", "Spot deviations with statistical and ML methods."),
                    ("Pattern & Template Clustering", "Group similar loglines into explainable patterns."),
                    ("Log Search, Filtering & Facets", "Slice and dice across hosts, services, attributes."),
                    ("Timeline View & Heatmaps", "Visualize spikes, bursts, and drifts over time."),
                ]
            ),
        ),
        page_section(
            "Advanced Intelligence (Phase 2)",
            feature_cards(
                [
                    ("Multi-Source Correlation", "Blend signals across systems and services."),
                    ("Sequence / Path Analysis", "Understand before/after failure sequences."),
                    ("Health Scoring", "Score clusters, nodes, devices for stability."),
                    ("Explainable Anomalies", "Context on what drove a spike or drift."),
                ]
            ),
        ),
        page_section(
            "Enterprise Features (Phase 3)",
            feature_cards(
                [
                    ("Multi-Tenancy", "Isolated tenants, shared control plane."),
                    ("Role-Based Access Control", "Granular permissions over data and actions."),
                    ("Data Governance & Retention", "Manage lifecycle and compliance."),
                    ("SSO & Integrations", "Plug into identity providers and ecosystems."),
                ]
            ),
        ),
    ],
    fluid=True,
    className="py-4",
)

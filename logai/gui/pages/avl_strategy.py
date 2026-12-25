import dash_bootstrap_components as dbc
from dash import html

from logai.gui.pages.layouts import page_section


avl_ascii = """
┌─────────────────────────────────────────────────────────────────┐
│                    DATA INGESTION LAYER                         │
├─────────────────────────────────────────────────────────────────┤
│  Ruptela Devices  ──┐                                           │
│  Teltonika Devices ─┼──► HAProxy ──► RabbitMQ ──► Elixir Engine │
│  Other AVL Sources ─┘         (Load Balance)  (Queue)  (Parser) │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    YOUR CURRENT SYSTEM                          │
├─────────────────────────────────────────────────────────────────┤
│  Log Analytics System (Node.js + PostgreSQL)                    │
│  - Basic log storage                                            │
│  - Simple querying                                              │
│  - Basic correlation                                            │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    TARGET SYSTEM                                │
├─────────────────────────────────────────────────────────────────┤
│  AVL Telemetry Intelligence Platform                            │
│  + Device-specific parsing (Ruptela/Teltonika protocols)        │
│  + Real-time anomaly detection (LogAI integration)              │
│  + Vehicle health scoring                                       │
│  + Geospatial analytics                                         │
│  + Predictive maintenance                                       │
│  + Multi-tenant fleet management                                │
└─────────────────────────────────────────────────────────────────┘
"""


layout = dbc.Container(
    [
        page_section(
            "🚗 AVL Telemetry Intelligence Platform",
            html.P(
                "Product strategy & implementation roadmap for Teltonika/Ruptela and other AVL streams. This distills the strategy doc (e.g., /mnt/data/product_strategy.md) into a UI-friendly view.",
                className="logai-muted",
            ),
        ),
        page_section(
            "Executive Summary",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    [
                        html.H5("Vision"),
                        html.P(
                            "Build an end-to-end telemetry intelligence platform that transforms raw AVL data from Ruptela/Teltonika devices into actionable insights for fleet management, vehicle health monitoring, and predictive maintenance.",
                            className="logai-muted",
                        ),
                    ]
                ),
            ),
        ),
        page_section(
            "Current Architecture Understanding",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(html.Pre(avl_ascii, className="text-white")),
            ),
        ),
        page_section(
            "Data Sources: Teltonika & Ruptela",
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            className="logai-card h-100",
                            children=dbc.CardBody(
                                [
                                    html.H5("Teltonika (Codec 8/8E) Highlights"),
                                    html.P(
                                        "IMEI, timestamp, priority, GPS (lon/lat/alt/angle/sat/speed), 200+ IO elements (ignition, battery voltage, GSM signal, odometer, RPM, fuel, DTCs, CAN).",
                                        className="logai-muted",
                                    ),
                                ]
                            ),
                        ),
                        md=6,
                    ),
                    dbc.Col(
                        dbc.Card(
                            className="logai-card h-100",
                            children=dbc.CardBody(
                                [
                                    html.H5("Ruptela (v1.82+) Highlights"),
                                    html.P(
                                        "Packet length, IMEI, command ID, GPS (lon/lat/alt/angle/sat/speed/HDOP), IO elements (ignition, voltage, battery, odometer, RPM, fuel, coolant temp, driver behavior).",
                                        className="logai-muted",
                                    ),
                                ]
                            ),
                        ),
                        md=6,
                    ),
                ],
                className="g-3",
            ),
        ),
        page_section(
            "Key Data Categories",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.Ul(
                        className="logai-muted",
                        children=[
                            html.Li("Location: GPS, speed, heading → route optimization, geofencing."),
                            html.Li("Engine: RPM, temp, fuel → performance monitoring."),
                            html.Li("Battery/Power: voltage/current → health prediction."),
                            html.Li("Driver: acceleration/braking/cornering → behavior scoring."),
                            html.Li("Diagnostics: DTCs, OBD-II → predictive maintenance."),
                            html.Li("Connectivity: GSM signal, satellites → reliability."),
                        ],
                    )
                ),
            ),
        ),
        page_section(
            "Requirements",
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            className="logai-card h-100",
                            children=dbc.CardBody(
                                [
                                    html.H5("P0 (Must Have)"),
                                    html.Ul(
                                        className="logai-muted",
                                        children=[
                                            html.Li("Multi-protocol parser (Teltonika/Ruptela binary)."),
                                            html.Li("RabbitMQ consumer, device registration."),
                                            html.Li("GPS tracking & history, basic alerts."),
                                            html.Li("Historical storage & querying."),
                                        ],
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
                                    html.H5("P1 (Should Have)"),
                                    html.Ul(
                                        className="logai-muted",
                                        children=[
                                            html.Li("LogAI anomaly detection integration."),
                                            html.Li("Vehicle health scoring, driver behavior."),
                                            html.Li("Custom parsing templates, multi-tenancy."),
                                            html.Li("REST API for integrations."),
                                        ],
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
                                    html.H5("P2 (Nice to Have)"),
                                    html.Ul(
                                        className="logai-muted",
                                        children=[
                                            html.Li("Predictive maintenance ML models."),
                                            html.Li("Route optimization, fuel analytics."),
                                            html.Li("Natural language querying, mobile app, white-label."),
                                        ],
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
            "Non-Functional Targets",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.Ul(
                        className="logai-muted",
                        children=[
                            html.Li("Latency: <500ms device to dashboard; throughput: 10k+ msg/s."),
                            html.Li("Availability: 99.9%; retention: 1y hot / 5y cold."),
                            html.Li("Scale: 100k+ devices."),
                        ],
                    )
                ),
            ),
        ),
        page_section(
            "Target Architecture (Summary)",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.Ul(
                        className="logai-muted",
                        children=[
                            html.Li("Device layer: Teltonika/Ruptela/OBD-II/other devices."),
                            html.Li("Ingestion: HAProxy → RabbitMQ → Elixir parser (binary decode)."),
                            html.Li("Processing: Node.js engine (parsing/enrichment/stream)."),
                            html.Li("Storage: PostgreSQL/Timescale, cache (Redis)."),
                            html.Li("Intelligence: LogAI engine (anomaly/clustering/patterns) + custom ML."),
                            html.Li("Presentation: Dashboard UI, REST API, WebSocket."),
                        ],
                    )
                ),
            ),
        ),
        page_section(
            "LogAI Integration Strategy",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    [
                        html.P(
                            "Map AVL JSON from the Elixir/RabbitMQ pipeline into LogAI: normalization of IO values, vectorization, clustering, anomaly detection, and correlation across devices.",
                            className="logai-muted",
                        ),
                        html.Ul(
                            className="logai-muted",
                            children=[
                                html.Li("Loading: RabbitMQ consumer → LogAI."),
                                html.Li("Preprocessing: normalize IO ranges, handle GPS fields."),
                                html.Li("Vectorization: convert IO parameters to feature vectors."),
                                html.Li("Anomaly Detection: detect unusual vehicle behavior; clustering for behaviors/events."),
                            ],
                        ),
                    ]
                ),
            ),
        ),
        page_section(
            "Roadmap (Weeks 1–12)",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    [
                        html.H5("Phase 1: Foundation (Weeks 1–4)"),
                        html.P(
                            "Parsers, RabbitMQ consumer, schema, device management, basic map/dashboard.",
                            className="logai-muted",
                        ),
                        html.H5("Phase 2: Intelligence (Weeks 5–8)"),
                        html.P(
                            "LogAI integration, AVL preprocessor, anomaly/alerting, driver and health scoring, analytics dashboard, API docs.",
                            className="logai-muted",
                        ),
                        html.H5("Phase 3: Advanced (Weeks 9–12)"),
                        html.P(
                            "Trip detection, geofencing, fuel analytics, maintenance predictions, multi-tenant, performance tuning, load tests, docs/training.",
                            className="logai-muted",
                        ),
                    ]
                ),
            ),
        ),
        page_section(
            "Open Questions",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    html.Ul(
                        className="logai-muted",
                        children=[
                            html.Li("Exact JSON format emitted by Elixir parser?"),
                            html.Li("Device models in use (Teltonika/Ruptela)?"),
                            html.Li("Current RabbitMQ message volume?"),
                            html.Li("Known anomalies of interest?"),
                            html.Li("Current alerting mechanisms?"),
                        ],
                    )
                ),
            ),
        ),
        page_section(
            "Reference Parsers (JS snippets)",
            dbc.Card(
                className="logai-card",
                children=dbc.CardBody(
                    [
                        html.P(
                            "Teltonika and Ruptela parser snippets are captured in the strategy. Implementations belong in the Node/Elixir ingestion tier; LogAI consumes the parsed JSON.",
                            className="logai-muted",
                        ),
                        html.P(
                            "Priority files: teltonika-parser.js, ruptela-parser.js, rabbitmq-consumer.js, DB migrations, logai-bridge.js, custom avl-preprocessor.py.",
                            className="logai-muted",
                        ),
                    ]
                ),
            ),
        ),
    ],
    fluid=True,
    className="py-4",
)

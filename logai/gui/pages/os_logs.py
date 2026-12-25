import os
import dash
import dash_bootstrap_components as dbc
import plotly.express as px
from dash import dcc, html, Input, Output, State, callback
import base64
import io
from datetime import datetime

from logai.parsers.os_parser import parse_os_logs, parse_os_logs_from_bytes


def layout():
    return dbc.Container(
        [
            html.Div(
                [
                    html.Div("OS Logs Analyzer", className="logai-pill mb-2"),
                    html.H2(
                        "Parse system logs (dmesg, syslog, messages, auth.log)",
                        style={"color": "var(--text)"},
                    ),
                    html.P(
                        "Upload, paste, or live-tail OS logs to generate insights.",
                        style={"color": "var(--text)"},
                    ),
                ],
                className="mb-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H5("Input", style={"color": "var(--text)"}),
                                    dcc.Upload(
                                        id="oslog-upload",
                                        children=html.Div(["Drag and Drop or Select Files"], style={"color": "var(--text)"}),
                                        multiple=True,
                                        style={
                                            "height": "80px",
                                            "lineHeight": "80px",
                                            "borderWidth": "1px",
                                            "borderStyle": "dashed",
                                            "borderRadius": "8px",
                                            "textAlign": "center",
                                            "margin": "10px",
                                            "color": "var(--text)",
                                        },
                                    ),
                                    html.Div("Or paste logs:", className="mt-2", style={"color": "var(--text)"}),
                                    dcc.Textarea(
                                        id="oslog-textarea",
                                        style={"width": "100%", "height": "120px", "color": "var(--text)", "background": "var(--panel)"},
                                        placeholder="Paste raw OS logs here...",
                                    ),
                                    dbc.Checklist(
                                        options=[{"label": "Enable live tail from /var/log/syslog", "value": "tail"}],
                                        value=[],
                                        id="oslog-tail-enable",
                                        className="mt-2",
                                    ),
                                    dcc.Interval(id="oslog-tail-interval", interval=2000, n_intervals=0, disabled=True),
                                    dbc.Button("Analyze Logs", id="oslog-analyze-btn", color="info", className="mt-3"),
                                    html.Div(id="oslog-status", className="mt-2"),
                                ]
                            ),
                            className="logai-card",
                        ),
                        md=4,
                    ),
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H5("Summary", style={"color": "var(--text)"}),
                                    html.Div(id="oslog-summary"),
                                    html.Hr(),
                                    html.Div(
                                        [
                                            html.H6("Severity Distribution", style={"color": "var(--text)"}),
                                            dcc.Graph(id="oslog-severity-chart"),
                                        ]
                                    ),
                                    html.Div(
                                        [
                                            html.H6("Errors Over Time", style={"color": "var(--text)"}),
                                            dcc.Graph(id="oslog-errors-chart"),
                                        ]
                                    ),
                                    html.Div(
                                        [
                                            html.H6("Top Services", style={"color": "var(--text)"}),
                                            dcc.Graph(id="oslog-services-chart"),
                                        ]
                                    ),
                                ]
                            ),
                            className="logai-card",
                        ),
                        md=8,
                    ),
                ],
                className="g-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H5("Security Events", style={"color": "var(--text)"}),
                                    html.Div(id="oslog-security"),
                                ]
                            ),
                            className="logai-card",
                        ),
                        md=6,
                    ),
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H5("Kernel Events", style={"color": "var(--text)"}),
                                    html.Div(id="oslog-kernel"),
                                ]
                            ),
                            className="logai-card",
                        ),
                        md=6,
                    ),
                ],
                className="g-3 mt-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H5("Anomalies", style={"color": "var(--text)"}),
                                    html.Div(id="oslog-anomalies"),
                                ]
                            ),
                            className="logai-card",
                        )
                    )
                ],
                className="g-3 mt-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H5("Raw Logs (sample)", style={"color": "var(--text)"}),
                                    html.Div(id="oslog-raw", style={"maxHeight": "300px", "overflowY": "auto"}),
                                ]
                            ),
                            className="logai-card",
                        )
                    )
                ],
                className="g-3 mt-3",
            ),
        ],
        fluid=True,
        className="py-3",
    )


def _parse_contents(contents, filename):
    if not contents:
        return None
    if "," not in contents:
        return None
    try:
        _, content_string = contents.split(",", 1)
        decoded = base64.b64decode(content_string)
        return {"content": decoded, "filename": filename or ""}
    except Exception:
        return None


def _build_figures(report):
    severity_counts = report.get("severity_counts", {})
    errors_over_time = report.get("errors_over_time", {})
    services = report.get("top_services", [])

    sev_labels = list(severity_counts.keys())
    sev_values = list(severity_counts.values())
    severity_fig = px.pie(
        names=sev_labels,
        values=sev_values,
        title="Severity",
    ) if sev_labels else px.pie(title="Severity")

    if errors_over_time:
        times = list(errors_over_time.keys())
        vals = [errors_over_time[t] for t in times]
        errors_fig = px.bar(x=times, y=vals, title="Errors over time")
    else:
        errors_fig = px.bar(title="Errors over time")

    if services:
        svc_names = [s for s, _ in services]
        svc_vals = [v for _, v in services]
        services_fig = px.bar(x=svc_vals, y=svc_names, orientation="h", title="Top services")
    else:
        services_fig = px.bar(title="Top services")

    return severity_fig, errors_fig, services_fig


@callback(
    Output("oslog-summary", "children"),
    Output("oslog-severity-chart", "figure"),
    Output("oslog-errors-chart", "figure"),
    Output("oslog-services-chart", "figure"),
    Output("oslog-security", "children"),
    Output("oslog-kernel", "children"),
    Output("oslog-anomalies", "children"),
    Output("oslog-raw", "children"),
    Output("oslog-status", "children"),
    Input("oslog-analyze-btn", "n_clicks"),
    Input("oslog-tail-interval", "n_intervals"),
    State("oslog-upload", "contents"),
    State("oslog-upload", "filename"),
    State("oslog-textarea", "value"),
    State("oslog-tail-enable", "value"),
    prevent_initial_call=True,
)
def analyze_os_logs(n_clicks, n_intervals, contents, filenames, textarea, tail_enable):
    try:
        tail_enabled = tail_enable and "tail" in tail_enable
        blobs = []
        if contents:
            filenames = filenames or ["" for _ in contents]
            for c, f in zip(contents, filenames):
                blob = _parse_contents(c, f)
                if blob:
                    blobs.append(blob)
        lines = []
        if textarea:
            lines.extend(io.StringIO(textarea).read().splitlines())
        if tail_enabled:
            syslog_path = "/var/log/syslog"
            try:
                with open(syslog_path, "r", encoding="utf-8", errors="replace") as f:
                    lines.extend(f.readlines()[-500:])
            except Exception:
                pass

        if blobs:
            report = parse_os_logs_from_bytes(blobs)
        elif lines:
            report = parse_os_logs(lines)
        else:
            return (
                html.Div("No data provided.", className="logai-muted"),
                px.pie(),
                px.bar(),
                px.bar(),
                html.Div(""),
                html.Div(""),
                html.Div(""),
                html.Div(""),
                html.Div(""),
            )

        severity_fig, errors_fig, services_fig = _build_figures(report)
        summary = report.get("summary", {})
        security_events = report.get("security_events", [])
        kernel_events = report.get("kernel_events", [])
        anomalies = report.get("anomalies", [])
        raw = report.get("raw", [])

        def _list_events(evts):
            if not evts:
                return html.Div("None", className="logai-muted")
            items = []
            for e in evts[:20]:
                ts = e.get("timestamp_raw") or ""
                svc = e.get("service") or ""
                msg = e.get("message") or ""
                items.append(html.Div(f"{ts} {svc}: {msg}", className="small"))
            return html.Div(items)

        summary_div = html.Div(
            [
                html.Div(f"Total lines: {summary.get('total_lines', 0)}"),
                html.Div(f"Log type: {summary.get('log_type', 'unknown')}"),
                html.Div(f"Unique services: {summary.get('unique_services', 0)}"),
            ]
        )

        raw_div = html.Div(
            [
                html.Div(
                    f"{r.get('timestamp_raw') or ''} {r.get('service') or ''}: {r.get('message')}",
                    className="small",
                )
                for r in raw[:200]
            ]
        )

        return (
            summary_div,
            severity_fig,
            errors_fig,
            services_fig,
            _list_events(security_events),
            _list_events(kernel_events),
            _list_events(anomalies),
            raw_div,
            html.Div("Analysis complete.", className="logai-muted"),
        )
    except Exception as exc:
        empty_fig = px.bar()
        return (
            html.Div(f"Error: {exc}", className="logai-badge-error"),
            empty_fig,
            empty_fig,
            empty_fig,
            html.Div(""),
            html.Div(""),
            html.Div(""),
            html.Div(""),
            html.Div(f"Error: {exc}", className="logai-badge-error"),
    )

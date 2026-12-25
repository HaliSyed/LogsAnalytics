import base64
import gzip
import io
import json
import re

import dash
import plotly.express as px
from dash import Input, Output, State, callback, dcc, html

from logai.parsers.os_parser import parse_os_logs_text

# Safe register for projects not using Dash pages
try:
    dash.register_page(__name__, path="/oslogs", name="OS Logs")
except Exception:
    pass


def _read_tail_syslog(max_lines: int = 200) -> str:
    path = "/var/log/syslog"
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        return "".join(lines[-max_lines:])
    except Exception:
        return ""


def _decode_upload(contents_list, filenames):
    if not contents_list:
        return ""
    blob_lines = []
    for content, fname in zip(contents_list, filenames or []):
        try:
            header, data = content.split(",", 1)
            decoded = base64.b64decode(data)
            if fname and fname.endswith(".gz"):
                with gzip.GzipFile(fileobj=io.BytesIO(decoded)) as gz:
                    blob_lines.append(gz.read().decode("utf-8", errors="replace"))
            else:
                blob_lines.append(decoded.decode("utf-8", errors="replace"))
        except Exception:
            continue
    return "\n".join(blob_lines)


layout = html.Div(
    [
        html.H2("OS Logs Analyzer"),
        html.P("Upload or paste system logs (syslog/messages/auth/dmesg) for quick insights."),
        dcc.Upload(
            id="oslog_upload",
            children=html.Div(["Drag and drop or click to select log files"]),
            multiple=True,
            style={
                "border": "1px dashed #888",
                "padding": "12px",
                "marginBottom": "12px",
                "cursor": "pointer",
            },
        ),
        html.Label("Paste raw logs"),
        dcc.Textarea(id="oslog_paste", style={"width": "100%", "height": "200px", "marginBottom": "12px"}),
        dcc.Checklist(
            id="oslog_tail",
            options=[{"label": "Live Tail /var/log/syslog", "value": "on"}],
            value=[],
        ),
        dcc.Interval(id="oslog_interval", interval=2000, n_intervals=0),
        html.Div(id="os_results", className="mt-3"),
    ]
)


@callback(
    Output("os_results", "children"),
    Input("oslog_upload", "contents"),
    Input("oslog_paste", "value"),
    Input("oslog_tail", "value"),
    Input("oslog_interval", "n_intervals"),
    State("oslog_upload", "filename"),
)
def render_os_logs(contents, paste_value, tail_value, _n, filenames):
    try:
        text = ""
        if tail_value and "on" in tail_value:
            text = _read_tail_syslog()
        elif contents:
            text = _decode_upload(contents, filenames)
        elif paste_value:
            text = paste_value

        if not text:
            return html.Div("No log data provided.", className="logai-muted")

        parsed = parse_os_logs_text(text)
        raw_lines = parsed.get("raw", [])
        raw_display = "\n".join(
            f"{idx+1}: {line.get('timestamp_raw') or ''} {line.get('service') or ''}: {line.get('message') or ''}"
            for idx, line in enumerate(raw_lines)
        )

        sev_counts = parsed.get("severity_counts", {})
        sev_fig = px.pie(
            names=list(sev_counts.keys()),
            values=list(sev_counts.values()),
            title="Severity Distribution",
        )

        errors_over_time = parsed.get("errors_over_time", {})
        if isinstance(errors_over_time, dict):
            errors_over_time = errors_over_time.items()
        err_fig = px.bar(
            x=[str(k) for k, _ in errors_over_time],
            y=[v for _, v in errors_over_time],
            title="Errors per Time Bucket",
        )

        services = parsed.get("top_services", [])
        svc_fig = px.bar(
            x=[s for s, _ in services],
            y=[c for _, c in services],
            title="Top Services",
        )

        security = parsed.get("security_events", [])
        kernel = parsed.get("kernel_events", [])
        anomalies = parsed.get("anomalies", [])

        return html.Div(
            [
                html.H4("Summary"),
                html.Ul(
                    [
                        html.Li(f"Total lines: {parsed.get('summary', {}).get('total_lines', 0)}"),
                        html.Li(f"Log type: {parsed.get('summary', {}).get('log_type', 'unknown')}"),
                        html.Li(f"Unique services: {parsed.get('summary', {}).get('unique_services', 0)}"),
                    ]
                ),
                html.Div(
                    [
                        dcc.Graph(figure=sev_fig),
                        dcc.Graph(figure=err_fig),
                        dcc.Graph(figure=svc_fig),
                    ],
                    style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(280px, 1fr))", "gap": "12px"},
                ),
                html.H4("Security Events"),
                html.Ul([html.Li(f"{e.get('timestamp_raw')}: {e.get('message')}") for e in security[:50]]),
                html.H4("Kernel Events"),
                html.Ul([html.Li(f"{e.get('timestamp_raw')}: {e.get('message')}") for e in kernel[:50]]),
                html.H4("Anomalies"),
                html.Ul([html.Li(json.dumps(a)) for a in anomalies]) if anomalies else html.Div("None detected"),
                html.H4("Raw Logs (sample)"),
                html.Pre(raw_display, style={"maxHeight": "320px", "overflowY": "auto"}),
            ],
            className="logai-card",
        )
    except Exception as exc:
        return html.Div(f"Failed to parse OS logs: {exc}", className="logai-badge-error")

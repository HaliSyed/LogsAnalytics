#
# Switch visible content within the Analyze Logs page to avoid duplicate IDs.
#
import json
import dash_bootstrap_components as dbc
import plotly.express as px
from dash import Input, Output, State, callback, html, dcc

from logai.gui.pages import pattern as pattern_page
from logai.gui.pages import clustering as clustering_page
from logai.gui.pages import anomaly_detection as anomaly_page
from logai.gui.utils.decoder_safe import (
    decode_teltonika,
    decode_ruptela,
    decode_eco5,
    decode_unknown,
)
from logai.gui.utils.telemetry_parser import detect_protocol
from logai.parsers.os_parser import parse_os_logs, parse_os_logs_from_bytes
from logai.parsers.windows_parser import is_windows_log, parse_windows_logs_from_bytes
import base64
import gzip
import io
import os
import subprocess
import datetime
import socket


UNIVERSAL_STYLE = {
    "backgroundColor": "#0d1117",
    "color": "#e6edf3",
    "padding": "12px",
    "borderRadius": "8px",
    "whiteSpace": "pre-wrap",
    "border": "1px solid #30363d",
    "maxHeight": "600px",
    "overflowY": "auto",
}

TEXTBOX_STYLE = {
    'backgroundColor': '#2d2d3d',  # Dark background
    'color': '#e0e0e0',             # Light text
    'borderColor': '#404050',
    'borderWidth': '1px',
    'borderStyle': 'solid',
    'borderRadius': '4px',
    'padding': '10px',
    'fontFamily': 'monospace',
    'fontSize': '12px'
}

@callback(Output("analyze-tab-content", "children"), Input("analyze-tabs", "value"))
def render_analyze_tab(tab_value):
    if tab_value == "clustering":
        return html.Div(clustering_page.layout)
    if tab_value == "anomaly":
        return html.Div(anomaly_page.layout)
    if tab_value == "telemetry":
        return html.Div(
            [
                html.P(
                    "Parse telemetry files or raw hex. Select a file and click Parse, or paste hex below.",
                    className="logai-muted",
                ),
                html.Div(
                    [
                        html.Label("Telemetry file"),
                        dcc.Dropdown(id="telemetry-file-select", options=[], value=None, style={"color": "#0d1117"}),
                        html.Button(
                            "Refresh files",
                            id="telemetry-refresh",
                            n_clicks=0,
                            className="logai-button secondary mt-2",
                        ),
                        html.Button(
                            "Validate file (sample top lines)",
                            id="telemetry-parse-btn",
                            n_clicks=0,
                            className="logai-button mt-2 ms-2",
                        ),
                        html.Button(
                            "Split file into Teltonika/Ruptela JSONL",
                            id="telemetry-split-btn",
                            n_clicks=0,
                            className="logai-button secondary mt-2 ms-2",
                        ),
                        html.Label("Filter by status", className="mt-2"),
                        dcc.Dropdown(
                            id="telemetry-status-filter",
                            options=[
                                {"label": "All", "value": "all"},
                                {"label": "Decoded", "value": "decoded"},
                                {"label": "Errors", "value": "errors"},
                                {"label": "Invalid JSON", "value": "invalid_json"},
                                {"label": "Invalid Hex", "value": "invalid_hex"},
                                {"label": "Missing Fields", "value": "missing_fields"},
                                {"label": "Unknown Protocol", "value": "unknown_protocol"},
                                {"label": "Decoder Error", "value": "decoder_error"},
                            ],
                            value="all",
                            style={"color": "#0d1117"},
                        ),
                        html.Div(id="telemetry-split-status", className="mt-2"),
                        html.Div(id="telemetry-parse-summary", className="mt-2"),
                        html.Div(id="telemetry-parse-table", className="mt-2"),
                    ],
                    className="logai-card mb-3",
                ),
                html.Div(
                    [
                        html.Label("Paste AVL hex payload"),
                        dcc.Textarea(
                            id="avl-hex-input",
                            style={"width": "100%", "height": "140px", "color": "#f8f9fa", "background": "#0d1117"},
                            placeholder="Paste Codec8/8E hex or Ruptela hex packet here",
                        ),
                        html.Br(),
                        html.Button(
                            "Parse telemetry hex",
                            id="avl-parse-btn",
                            n_clicks=0,
                            className="logai-button mt-2",
                        ),
                        html.Div(id="avl-parse-output", className="mt-2"),
                    ],
                    className="logai-card",
                ),
            ],
            style={"color": "#f8f9fa"},
        )
    if tab_value == "oslogs":
        return html.Div(
            [
                html.Div(
                    [
                        html.H5("OS Logs Input", style={"color": "#f8f9fa"}),
                        dcc.Upload(
                            id="oslogs-upload",
                            children=html.Div("Drag and Drop or Select Files (syslog, auth, dmesg, .gz; Windows .evtx, event XML, JSON Lines, Event Viewer CSV)", style={"color": "#f8f9fa"}),
                            multiple=True,
                            style={
                                "height": "80px",
                                "lineHeight": "80px",
                                "borderWidth": "1px",
                                "borderStyle": "dashed",
                                "borderRadius": "8px",
                                "textAlign": "center",
                                "margin": "10px",
                                "color": "#f8f9fa",
                            },
                        ),
                        html.Div("Or paste logs:", style={"color": "#f8f9fa"}),
                        dcc.Textarea(
                            id="oslogs-textarea",
                            style={"width": "100%", "height": "100px", "color": "#f8f9fa", "background": "#0d1117"},
                            placeholder="Paste OS logs here...",
                        ),
                        dbc.Checklist(
                            options=[{"label": "Enable live tail from /var/log/syslog", "value": "tail"}],
                            value=[],
                            id="oslogs-tail-enable",
                            className="mt-2",
                        ),
                        dcc.Interval(id="oslogs-tail-interval", interval=2000, n_intervals=0, disabled=True),
                        dbc.Button("Analyze OS Logs", id="oslogs-analyze-btn", color="info", className="mt-2"),
                        html.Div(id="oslogs-status", className="mt-2"),
                    ],
                    className="logai-card mb-3",
                ),
                dbc.Row(
                    [
                        dbc.Col(
                            dbc.Card(
                                dbc.CardBody(
                                    [
                                        html.H5("Summary", style={"color": "#f8f9fa"}),
                                        html.Div(id="oslogs-summary"),
                                        html.Div(
                                            [
                                                html.H6("Severity", style={"color": "#f8f9fa"}),
                                                dcc.Graph(id="oslogs-sev-chart"),
                                            ]
                                        ),
                                        html.Div(
                                            [
                                                html.H6("Errors Over Time", style={"color": "#f8f9fa"}),
                                                dcc.Graph(id="oslogs-errors-chart"),
                                            ]
                                        ),
                                        html.Div(
                                            [
                                                html.H6("Top Services", style={"color": "#f8f9fa"}),
                                                dcc.Graph(id="oslogs-services-chart"),
                                            ]
                                        ),
                                    ]
                                ),
                                className="logai-card",
                            ),
                            md=8,
                        ),
                        dbc.Col(
                            [
                                dbc.Card(
                                    dbc.CardBody(
                                        [html.H5("Security Events", style={"color": "#f8f9fa"}), html.Div(id="oslogs-security")]
                                    ),
                                    className="logai-card mb-3",
                                ),
                                dbc.Card(
                                    dbc.CardBody([
                                        html.H5("Kernel Events", style={"color": "#f8f9fa"}),
                                        html.Div(
                                            id="oslogs-kernel",
                                            style={"color": "#f8f9fa", "backgroundColor": "#0d1117", "padding": "8px", "borderRadius": "6px"},
                                        ),
                                    ]),
                                    className="logai-card",
                                ),
                            ],
                            md=4,
                        ),
                    ],
                    className="g-3",
                ),
                dbc.Row(
                    [
                        dbc.Col(
                            dbc.Card(
                                dbc.CardBody(
                                    [html.H5("Anomalies", style={"color": "#f8f9fa"}), html.Div(id="oslogs-anomalies")]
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
                                        html.H5("Raw Logs (sample)", style={"color": "#f8f9fa"}),
                                        html.Div(id="oslogs-raw", style={"maxHeight": "300px", "overflowY": "auto"}),
                                    ]
                                ),
                                className="logai-card",
                            )
                        )
                    ],
                    className="g-3 mt-3",
                ),
            ],
            style={"color": "#f8f9fa"},
        )
    if tab_value == "osscripts":
        return html.Div(
            [
                html.H5("Run OS Scripts", style={"color": "#f8f9fa"}),
                html.Div(
                    [
                        html.Label("Remote IP", style={"color": "#f8f9fa"}),
                        dcc.Input(id="osscripts-remote-ip", type="text", style={"width": "100%"}),
                        html.Label("Remote Username", style={"color": "#f8f9fa", "marginTop": "6px"}),
                        dcc.Input(id="osscripts-remote-user", type="text", style={"width": "100%"}),
                        html.Label("Remote Password", style={"color": "#f8f9fa", "marginTop": "6px"}),
                        dcc.Input(id="osscripts-remote-pass", type="password", style={"width": "100%"}),
                        dbc.Checklist(
                            options=[{"label": "Run this script on remote server via SSH", "value": "remote"}],
                            value=[],
                            id="osscripts-remote-mode",
                            className="mt-2",
                            style={"color": "#f9f9fa"},
                        ),
                        html.Div("Local mode / Remote mode", className="logai-muted small"),
                        html.Button(
                            "Refresh scripts",
                            id="osscripts-refresh",
                            n_clicks=0,
                            className="logai-button secondary me-2 mt-2",
                        ),
                        dcc.Dropdown(id="osscripts-dropdown", options=[], value=None, style={"color": "#000"}),
                        dbc.Button(
                            "Run script",
                            id="osscripts-run-btn",
                            n_clicks=0,
                            color="info",
                            className="mt-2",
                        ),
                        html.Div(id="osscripts-status", className="mt-2"),
                        html.Pre(
                            id="osscripts-output",
                            style=UNIVERSAL_STYLE,
                            className="logai-card mt-2",
                        ),
                    ],
                    className="logai-card",
                ),
            ]
        )
    return html.Div(pattern_page.layout)


def safe_parse_hex(avl_hex_input):
    """
    UI handler for raw hex payload.
    NEVER indexes raw bytes.
    ALWAYS returns safe metadata.
    """
    if not avl_hex_input:
        return {"error": "empty_input"}

    cleaned = avl_hex_input.strip().replace(" ", "").upper()

    # Check valid hex only
    if any(c not in "0123456789ABCDEF" for c in cleaned):
        return {"error": "invalid_hex_characters"}

    if len(cleaned) % 2 != 0:
        return {"error": "odd_length_hex"}

    protocol = detect_protocol(cleaned, None)

    # Route through safe decoders
    if protocol == "teltonika":
        return decode_teltonika(cleaned, None)

    if protocol == "ruptela":
        return decode_ruptela(cleaned, None)

    if protocol == "eco5":
        return decode_eco5(cleaned, None)

    return decode_unknown(cleaned, None)


@callback(
    Output("avl-parse-output", "children"),
    Input("avl-parse-btn", "n_clicks"),
    State("avl-hex-input", "value"),
    prevent_initial_call=True,
)
def parse_avl(_, hex_text):
    parsed = safe_parse_hex(hex_text)
    if parsed.get("error"):
        return html.Div(f"Failed to parse: {parsed['error']}", className="logai-badge-error")
    decoded_block = html.Pre(
        json.dumps(parsed, indent=2, default=str),
        style={"background": "#0d1117", "color": "#f8f9fa", "padding": "12px", "borderRadius": "8px"},
    )
    table = dbc.Table(
        [
            html.Thead(html.Tr([html.Th("Key"), html.Th("Value")])),
            html.Tbody(
                [
                    html.Tr([html.Td("Protocol"), html.Td(parsed.get("protocol"))]),
                    html.Tr([html.Td("Frame length"), html.Td(parsed.get("frame_length"))]),
                    html.Tr([html.Td("Header sample"), html.Td(parsed.get("header_sample"))]),
                    html.Tr([html.Td("IMEI"), html.Td(parsed.get("imei"))]),
                ]
            ),
        ],
        bordered=False,
        striped=True,
        hover=True,
        className="table-dark",
    )
    return html.Div([table, html.Div([html.H5("Decoded AVL Data"), decoded_block], className="mt-3")], className="logai-card")


def _parse_uploads(contents, filenames):
    blobs = []
    if contents:
        filenames = filenames or ["" for _ in contents]
        for c, f in zip(contents, filenames):
            if not c or "," not in c:
                continue
            try:
                _, content_string = c.split(",", 1)
                decoded = base64.b64decode(content_string)
                blobs.append({"content": decoded, "filename": f})
            except Exception:
                continue
    return blobs


def _extract_os_text(contents_list, filenames):
    """
    Decode the first uploaded file content (base64, optional gzip) into text.
    """
    if not contents_list:
        return ""
    try:
        content = contents_list[0]
        fname = filenames[0] if filenames else ""
        if "," not in content:
            return ""
        _, content_string = content.split(",", 1)
        decoded = base64.b64decode(content_string)
        if fname.endswith(".gz"):
            decoded = gzip.decompress(decoded)
        return decoded.decode("utf-8", errors="ignore")
    except Exception:
        return ""


@callback(
    Output("oslogs-summary", "children"),
    Output("oslogs-sev-chart", "figure"),
    Output("oslogs-errors-chart", "figure"),
    Output("oslogs-services-chart", "figure"),
    Output("oslogs-security", "children"),
    Output("oslogs-kernel", "children"),
    Output("oslogs-anomalies", "children"),
    Output("oslogs-raw", "children"),
    Output("oslogs-status", "children"),
    Input("oslogs-analyze-btn", "n_clicks"),
    Input("oslogs-tail-interval", "n_intervals"),
    State("oslogs-upload", "contents"),
    State("oslogs-upload", "filename"),
    State("oslogs-textarea", "value"),
    State("oslogs-tail-enable", "value"),
    prevent_initial_call=True,
)
def analyze_oslogs(_, n_intervals, contents, filenames, textarea, tail_enable):
    try:
        tail_enabled = tail_enable and "tail" in tail_enable
        text_blob = ""
        windows_report = None
        if contents:
            blobs = _parse_uploads(contents, filenames)
            if blobs and is_windows_log(blobs[0]["filename"], blobs[0]["content"]):
                windows_report = parse_windows_logs_from_bytes(blobs)
            else:
                text_blob = _extract_os_text(contents, filenames)
        elif textarea and is_windows_log("", textarea.encode("utf-8", errors="ignore")):
            windows_report = parse_windows_logs_from_bytes([{"content": textarea.encode("utf-8"), "filename": ""}])
        elif textarea:
            text_blob = textarea
        elif tail_enabled:
            try:
                with open("/var/log/syslog", "r", encoding="utf-8", errors="replace") as f:
                    text_blob = "".join(f.readlines()[-500:])
            except Exception:
                text_blob = ""

        if not text_blob and windows_report is None:
            empty_fig = px.bar()
            return (
                html.Div("No data provided.", className="logai-muted"),
                px.pie(),
                empty_fig,
                empty_fig,
                html.Div(""),
                html.Div(""),
                html.Div(""),
                html.Div(""),
                html.Div("No data provided.", className="logai-muted"),
            )

        report = windows_report if windows_report is not None else parse_os_logs(text_blob)

        severity_counts = report.get("severity_counts", {})
        errors_over_time = report.get("errors_over_time", {})
        services = report.get("top_services", [])

        # Build figures
        if severity_counts:
            sev_fig = px.pie(names=list(severity_counts.keys()), values=list(severity_counts.values()), title="Severity")
        else:
            sev_fig = px.pie(title="Severity")

        if errors_over_time:
            times = list(errors_over_time.keys())
            vals = [errors_over_time[t] for t in times]
            err_fig = px.bar(x=times, y=vals, title="Errors over time")
        else:
            err_fig = px.bar(title="Errors over time")

        if services:
            svc_names = [s for s, _ in services]
            svc_vals = [v for _, v in services]
            svc_fig = px.bar(x=svc_vals, y=svc_names, orientation="h", title="Top services")
        else:
            svc_fig = px.bar(title="Top services")

        summary = report.get("summary", {})
        security_events = report.get("security_events", [])
        kernel_events = report.get("kernel_events", [])
        anomalies = report.get("anomalies", [])
        raw = report.get("raw", [])

        def _list_events(evts):
            if not evts:
                return html.Div("None", className="logai-muted", style={"color": "#f8f9fa", "backgroundColor": "#0d1117", "padding": "8px", "borderRadius": "4px"})
            items = []
            for e in evts[:20]:
                ts = e.get("timestamp_raw") or ""
                svc = e.get("service") or ""
                msg = e.get("message") or ""
                items.append(html.Div(f"{ts} {svc}: {msg}", className="small", style={"color": "#f8f9fa", "backgroundColor": "#0d1117", "padding": "4px", "borderRadius": "2px", "marginBottom": "4px"}))
            return html.Div(items, style={"backgroundColor": "#0d1117", "padding": "8px", "borderRadius": "4px"})

        summary_div = html.Div(
            [
                html.Div(f"Total lines: {summary.get('total_lines', 0)}", style={"color": "#f8f9fa"}),
                html.Div(f"Log type: {summary.get('log_type', 'unknown')}", style={"color": "#f8f9fa"}),
                html.Div(f"Unique services: {summary.get('unique_services', 0)}", style={"color": "#f8f9fa"}),
            ]
        )

        raw_div = html.Div(
            [
                html.Div(
                    f"{r.get('timestamp_raw') or ''} {r.get('service') or ''}: {r.get('message')}",
                    className="small",
                    style={"color": "#f8f9fa", "backgroundColor": "#0d1117", "padding": "4px", "marginBottom": "4px", "borderRadius": "2px"},
                )
                for r in raw[:200]
            ],
            style={"backgroundColor": "#0d1117", "padding": "8px", "borderRadius": "4px"}
        )

        return (
            summary_div,
            sev_fig,
            err_fig,
            svc_fig,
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
            px.pie(),
            empty_fig,
            empty_fig,
            html.Div(""),
            html.Div(""),
            html.Div(""),
            html.Div(""),
            html.Div(f"Error: {exc}", className="logai-badge-error"),
        )


SCRIPTS_BASE = os.environ.get(
    "LOGAI_SCRIPT_DIR", os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "scripts", "osscripts")
)


def _list_scripts():
    if not os.path.isdir(SCRIPTS_BASE):
        return []
    return [
        f
        for f in os.listdir(SCRIPTS_BASE)
        if os.path.isfile(os.path.join(SCRIPTS_BASE, f)) and not f.startswith(".")
    ]


@callback(
    Output("osscripts-dropdown", "options"),
    Output("osscripts-dropdown", "value"),
    Input("osscripts-refresh", "n_clicks"),
)
def refresh_scripts(_):
    scripts = _list_scripts()
    options = [{"label": s, "value": s} for s in scripts]
    value = scripts[0] if scripts else None
    return options, value


@callback(
    Output("osscripts-output", "children"),
    Output("osscripts-status", "children"),
    Input("osscripts-run-btn", "n_clicks"),
    State("osscripts-dropdown", "value"),
    State("osscripts-remote-mode", "value"),
    State("osscripts-remote-ip", "value"),
    State("osscripts-remote-user", "value"),
    State("osscripts-remote-pass", "value"),
    prevent_initial_call=True,
)
def run_script(_, script_name, remote_mode, remote_ip, remote_user, remote_pass):
    if not script_name:
        return html.Div("Select a script.", className="logai-muted"), html.Div()
    script_path = os.path.join(SCRIPTS_BASE, script_name)
    if not os.path.isfile(script_path):
        return html.Div("Script not found.", className="logai-badge-error"), html.Div()
    try:
        is_remote = remote_mode and "remote" in remote_mode
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        if is_remote:
            if not (remote_ip and remote_user and remote_pass):
                return html.Div("Remote IP/username/password required for remote mode.", className="logai-badge-error"), html.Div()
            cmd = f"sshpass -p '{remote_pass}' ssh -o StrictHostKeyChecking=no {remote_user}@{remote_ip} 'bash -s' < {script_path}"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
            try:
                remote_host = (
                    subprocess.run(
                        f"sshpass -p '{remote_pass}' ssh -o StrictHostKeyChecking=no {remote_user}@{remote_ip} 'hostname -f'",
                        shell=True,
                        capture_output=True,
                        text=True,
                        timeout=10,
                    ).stdout.strip()
                    or remote_ip
                )
            except Exception:
                remote_host = remote_ip
            log_name = f"{remote_host}_{timestamp}_{script_name}.log"
        else:
            result = subprocess.run(
                [script_path],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=os.path.dirname(SCRIPTS_BASE),
            )
            remote_host = socket.gethostname()
            log_name = f"{remote_host}_{timestamp}_{script_name}.log"
        output = result.stdout or ""
        err = result.stderr or ""
        content = output + ("\n" + err if err else "")
        os.makedirs("./logs", exist_ok=True)
        with open(os.path.join("./logs", log_name), "w", encoding="utf-8") as fp:
            fp.write(content)
        status = html.Div(f"Exit code: {result.returncode} | Log: ./logs/{log_name}", className="logai-muted")
        return html.Pre(content or "No output", style=UNIVERSAL_STYLE), status
    except Exception as exc:
        return html.Div(f"Error running script: {exc}", className="logai-badge-error"), html.Div()

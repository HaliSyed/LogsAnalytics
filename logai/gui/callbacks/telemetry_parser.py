import os
import json
from typing import List, Tuple
import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, html, dash_table

from logai.gui.file_manager import FileManager
from logai.gui.utils.telemetry_parser import process_log_line, validate_telemetry_log, extract_json_block


file_manager = FileManager()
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


def _split_file(path: str) -> Tuple[str, List[str]]:
    # Placeholder split stub; not implemented in this iteration.
    return "Not implemented", []


@callback(
    Output("telemetry-file-select", "options"),
    Output("telemetry-file-select", "value"),
    Input("telemetry-refresh", "n_clicks"),
)
def load_files(_):
    files = file_manager.uploaded_files()
    opts = [{"label": f, "value": f} for f in files]
    return opts, opts[0]["value"] if opts else None


@callback(
    Output("telemetry-parse-summary", "children"),
    Output("telemetry-parse-table", "children"),
    Input("telemetry-parse-btn", "n_clicks"),
    State("telemetry-file-select", "value"),
    State("telemetry-status-filter", "value"),
    prevent_initial_call=True,
)
def parse_telemetry_file(_, filename, status_filter):
    if not filename:
        return html.Div("Select a file to parse.", className="logai-muted"), html.Div()
    path = os.path.join(file_manager.base_directory, filename)
    report = validate_telemetry_log(path, max_lines=1000)
    summary_data = report.get("summary", {})
    metrics = report.get("metrics", {})
    rows = report.get("results", [])
    if not rows and "error" in summary_data:
        return html.Div(summary_data.get("error"), className="logai-badge-error"), html.Div()
    if not rows and not summary_data:
        return (
            html.Div(
                [
                    html.Div("No telemetry records detected in sample.", className="logai-muted"),
                    html.Div(f"Checked file: {path}", className="logai-muted"),
                ]
            ),
            html.Div(),
        )

    summary_items = [
        html.Div(f"Total lines: {summary_data.get('total_lines', 0)}"),
        html.Div(f"Lines with JSON: {summary_data.get('lines_with_json', 0)}"),
        html.Div(f"Valid JSON: {summary_data.get('lines_with_valid_json', 0)}"),
        html.Div(f"Valid hex: {summary_data.get('lines_with_valid_hex', 0)}"),
        html.Div(f"Decoded: {summary_data.get('lines_decoded', 0)}"),
        html.Div(f"Raw hex lines: {summary_data.get('raw_hex_lines', 0)}"),
        html.Div(f"Raw decoded: {summary_data.get('raw_hex_decoded', 0)}"),
        html.Div(f"Invalid JSON: {summary_data.get('invalid_json_count', 0)}"),
        html.Div(f"Invalid hex: {summary_data.get('invalid_hex_count', 0)}"),
        html.Div(f"Missing fields: {summary_data.get('missing_fields_count', 0)}"),
        html.Div(f"Unknown protocol: {summary_data.get('unknown_protocol_count', 0)}"),
        html.Div(f"Decoder errors: {summary_data.get('decoder_error_count', 0)}"),
    ]
    summary = html.Pre(json.dumps({"summary": summary_data}, indent=2), style=UNIVERSAL_STYLE)
    metrics_card = html.Pre(json.dumps({"metrics": metrics}, indent=2), style=UNIVERSAL_STYLE)

    filtered_rows = rows
    if status_filter and status_filter != "all":
        if status_filter == "errors":
            filtered_rows = [r for r in rows if r.get("status") != "decoded"]
        else:
            filtered_rows = [r for r in rows if r.get("status") == status_filter]

    table = dash_table.DataTable(
        data=filtered_rows[:200],
        columns=[
            {"name": "line", "id": "line_number"},
            {"name": "status", "id": "status"},
            {"name": "reason", "id": "reason"},
            {"name": "imei", "id": "imei"},
            {"name": "tracker_type", "id": "tracker_type"},
            {"name": "protocol", "id": "protocol_detected"},
            {"name": "line_type", "id": "raw_line_type"},
            {"name": "frame_len", "id": "decoded.frame_length"},
            {"name": "header", "id": "decoded.header_sample"},
        ],
        page_size=10,
        style_table={"overflowX": "auto", "maxHeight": "400px"},
        style_cell={"whiteSpace": "pre-line", "textAlign": "left"},
    )
    first_decoded = next((r for r in filtered_rows if r.get("decoded")), None)
    decoded_pre = None
    if first_decoded:
        decoded_pre = dbc.Card(
            dbc.CardBody(
                [
                    html.H5("Decoded AVL Data (sample)", className="mb-2"),
                    html.Pre(json.dumps(first_decoded.get("decoded", {}), indent=2), style=UNIVERSAL_STYLE),
                ]
            ),
            className="logai-card mt-2",
        )
    table_card = dbc.Card(dbc.CardBody([html.H5("Parsed sample"), table]), className="logai-card mt-2")
    return html.Div([summary, metrics_card, decoded_pre] if decoded_pre else [summary, metrics_card]), table_card


@callback(
    Output("telemetry-split-status", "children"),
    Input("telemetry-split-btn", "n_clicks"),
    State("telemetry-file-select", "value"),
    prevent_initial_call=True,
)
def split_telemetry_file(_, filename):
    if not filename:
        return html.Div("Select a file to split.", className="logai-muted")
    path = os.path.join(file_manager.base_directory, filename)
    tel_count = rup_count = unk_count = valid_json = 0
    total = 0
    out_dir = os.path.join(".", "output_splits")
    os.makedirs(out_dir, exist_ok=True)
    tel_path = os.path.abspath(os.path.join(out_dir, "teltonika.jsonl"))
    rup_path = os.path.abspath(os.path.join(out_dir, "ruptela.jsonl"))
    unk_path = os.path.abspath(os.path.join(out_dir, "unknown.jsonl"))
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fp, \
            open(tel_path, "w", encoding="utf-8") as ftel, \
            open(rup_path, "w", encoding="utf-8") as frup, \
            open(unk_path, "w", encoding="utf-8") as funk:
            for line in fp:
                total += 1
                obj, err = extract_json_block(line)
                if obj is None:
                    continue
                valid_json += 1
                tracker = str(obj.get("tracker_type", "")).lower()
                if "tel" in tracker or "fmb" in tracker:
                    ftel.write(json.dumps(obj) + "\n")
                    tel_count += 1
                elif "rupt" in tracker:
                    frup.write(json.dumps(obj) + "\n")
                    rup_count += 1
                else:
                    funk.write(json.dumps(obj) + "\n")
                    unk_count += 1
    except Exception as exc:
        return html.Pre(f"Failed to split file: {exc}", style=UNIVERSAL_STYLE)

    summary = {
        "file": path,
        "total_lines": total,
        "valid_json": valid_json,
        "teltonika": tel_count,
        "ruptela": rup_count,
        "unknown": unk_count,
        "outputs": {"teltonika": tel_path, "ruptela": rup_path, "unknown": unk_path},
    }
    return html.Pre(json.dumps(summary, indent=2), style=UNIVERSAL_STYLE)

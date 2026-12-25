#
# Folder scanning and log type detection for custom sources.
#
import os
from dash import html, dash_table, Input, Output, State, callback

from logai.gui.utils.log_sampler import inspect_folder


def _list_folder_files(folder: str):
    if not folder:
        return [], "Enter a folder path to scan."

    if not os.path.isdir(folder):
        return [], f"Folder not found: {folder}"

    files = [
        f
        for f in sorted(os.listdir(folder))
        if os.path.isfile(os.path.join(folder, f))
    ]

    if not files:
        return [], f"No files found in {folder}"

    return files, f"Found {len(files)} file(s) in {folder}"


@callback(
    Output("log-file-checklist", "options"),
    Output("log-file-checklist", "value"),
    Output("log-folder-status", "children"),
    Input("scan-folder-btn", "n_clicks"),
    State("log-folder-input", "value"),
)
def refresh_folder_files(_, folder):
    files, status = _list_folder_files(folder)
    options = [{"label": f, "value": f} for f in files]
    return options, files, status


@callback(
    Output("log-detection-table", "children"),
    Input("detect-log-types-btn", "n_clicks"),
    State("log-folder-input", "value"),
    State("log-file-checklist", "value"),
    State("log-sample-lines", "value"),
    State("log-app-tag", "value"),
)
def detect_log_types(_, folder, filenames, sample_lines, app_tag):
    if not filenames:
        return html.Div("Select at least one file to inspect.")

    results = inspect_folder(folder, filenames, limit=sample_lines or 20)

    for row in results:
        row["application"] = app_tag or "Unspecified"
        if row["preview"]:
            row["preview"] = row["preview"][:800] + (
                "..." if len(row["preview"]) > 800 else ""
            )

    columns = [
        {"name": "File", "id": "file"},
        {"name": "Detected Type", "id": "detected_type"},
        {"name": "Application", "id": "application"},
        {"name": "Lines Read", "id": "line_count"},
        {"name": "Preview (top lines)", "id": "preview"},
    ]

    return dash_table.DataTable(
        data=results,
        columns=columns,
        style_table={"overflowX": "auto", "maxHeight": "70vh", "overflowY": "auto"},
        style_cell={"whiteSpace": "pre-line", "textAlign": "left"},
        page_size=10,
    )

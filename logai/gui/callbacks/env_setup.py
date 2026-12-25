#
# Download NLTK resources from the GUI and wire DB gateway config.
#
import os
import nltk
from dash import Input, Output, State, callback, html, callback_context
from logai.gui.utils import db_gateway_client


def _ensure_dir(path: str):
    if path and not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


@callback(
    Output("nltk-download-status", "children"),
    Input("download-nltk-btn", "n_clicks"),
    State("nltk-data-dir", "value"),
    State("nltk-resources", "value"),
    prevent_initial_call=True,
)
def download_nltk(_, data_dir, resources):
    if not resources:
        return html.Div("Select at least one resource to download.", className="text-warning")

    data_dir = data_dir or ""
    _ensure_dir(data_dir)

    if data_dir:
        nltk.data.path.insert(0, data_dir)
    downloaded = []
    failed = []

    for res in resources:
        try:
            nltk.download(res, download_dir=data_dir, quiet=True)
            downloaded.append(res)
        except Exception as exc:
            failed.append(f"{res}: {exc}")

    messages = []
    if downloaded:
        messages.append(f"Downloaded: {', '.join(downloaded)}")
    if failed:
        messages.append("Errors: " + "; ".join(failed))
    if not messages:
        messages.append("Nothing downloaded.")

    return html.Div(messages)


@callback(
    Output("db-conn-status", "children"),
    Output("db-connections-list", "children"),
    Input("db-test-btn", "n_clicks"),
    Input("db-save-btn", "n_clicks"),
    State("db-conn-type", "value"),
    State("db-conn-name", "value"),
    State("db-conn-host", "value"),
    State("db-conn-port", "value"),
    State("db-conn-user", "value"),
    State("db-conn-password", "value"),
    State("db-conn-dbname", "value"),
    prevent_initial_call=True,
)
def handle_db_connections(test_clicks, save_clicks, conn_type, conn_name, host, port, user, pwd, dbname):
    ctx = callback_context
    if not ctx.triggered:
        return html.Div(), html.Div("No connections yet", className="text-muted")
    trig = ctx.triggered[0]["prop_id"].split(".")[0]

    payload = {
        "engine": conn_type,
        "host": host,
        "port": port,
        "username": user,
        "password": pwd,
        "database": dbname,
        "label": conn_name,
    }

    status_msg = html.Div()
    if trig == "db-test-btn":
        result = db_gateway_client.test_connection(payload)
        if isinstance(result, dict):
            ok = result.get("ok", False)
            message = result.get("message", str(result))
            status_class = "text-success" if ok else "text-danger"
            status_msg = html.Div(message, className=status_class)
        else:
            status_msg = html.Div(str(result), className="text-warning")
    elif trig == "db-save-btn":
        result = db_gateway_client.create_profile(payload)
        if isinstance(result, dict):
            ok = result.get("ok", False)
            message = result.get("message", result.get("profile_id", str(result)))
            status_class = "text-success" if ok else "text-danger"
            status_msg = html.Div(message, className=status_class)
        else:
            status_msg = html.Div(str(result), className="text-warning")

    # Get connections list
    profiles_result = db_gateway_client.list_profiles()
    profiles_list = []
    if isinstance(profiles_result, dict):
        # Handle response that might be {"profiles": [...]} or direct list
        profiles_data = profiles_result.get("profiles", [])
        if isinstance(profiles_data, list):
            profiles_list = profiles_data
    elif isinstance(profiles_result, list):
        profiles_list = profiles_result
    
    profiles_div = html.Div()
    if profiles_list:
        profiles_div = html.Ul(
            [
                html.Li(f"{p.get('label', p.get('profile_id', 'N/A'))} — {p.get('engine', 'N/A')} @ {p.get('host', 'N/A')}:{p.get('port', '')}")
                for p in profiles_list
            ]
        )
    else:
        profiles_div = html.Div("No connections yet", className="text-muted")

    return status_msg, profiles_div

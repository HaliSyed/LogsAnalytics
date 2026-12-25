import logging
from dash import html, dcc, Input, Output, State, callback
import dash_bootstrap_components as dbc

from logai.utils.credential_manager import get_credential_manager

logger = logging.getLogger(__name__)

DB_TYPES = [
    {'label': 'PostgreSQL', 'value': 'postgresql'},
    {'label': 'MySQL', 'value': 'mysql'},
    {'label': 'Cassandra', 'value': 'cassandra'},
    {'label': 'MongoDB', 'value': 'mongodb'},
]


def build_credential_fields(db_type):
    """Return the list of credential input components for a given db_type.

    This helper is used both by the layout (initial render) and by the
    callback that re-renders fields when the dropdown changes.
    """
    fields = [
        dbc.Row([
            dbc.Col(dbc.Label('Host / IP'), width=2),
            dbc.Col(dbc.Input(id='cred-host', type='text', placeholder='127.0.0.1'), width=6),
        ], className='mb-2'),
        dbc.Row([
            dbc.Col(dbc.Label('Port'), width=2),
            dbc.Col(dbc.Input(id='cred-port', type='text', placeholder='5432'), width=2),
        ], className='mb-2'),
        dbc.Row([
            dbc.Col(dbc.Label('Username'), width=2),
            dbc.Col(dbc.Input(id='cred-username', type='text', placeholder='db user'), width=4),
        ], className='mb-2'),
        dbc.Row([
            dbc.Col(dbc.Label('Password / Key'), width=2),
            dbc.Col(dbc.Input(id='cred-password', type='password', placeholder='password or key'), width=4),
        ], className='mb-2'),
    ]

    # Additional DB-specific hints
    if db_type == 'mongodb':
        fields.append(html.Div(html.Small('Note: For MongoDB you can use user/password or x.509/keys as needed.')))
    if db_type == 'cassandra':
        fields.append(html.Div(html.Small('Note: Cassandra may use SSL/username auth; provide whichever fields your cluster requires.')))

    # Hidden field for database_type to pass to callbacks
    fields.append(dcc.Input(id='cred-database-type', type='hidden', value=db_type))

    return fields


def layout():
    # Render initial credential fields for the default DB type so the page is
    # usable immediately on load (callbacks will still update fields when the
    # dropdown changes).
    initial_db_type = 'postgresql'
    return dbc.Container([
        html.H2("Database Connections"),
        html.P("Select a database type, provide credentials, test the connection, and save it for later."),

        dbc.Row([
            dbc.Col(dbc.Label("Database Type"), width=2),
            dbc.Col(dcc.Dropdown(id='db-type-dropdown', options=DB_TYPES, value=initial_db_type), width=6),
        ], className='mb-2'),

        # Populate initial children using the same helper used by the callback
        html.Div(build_credential_fields(initial_db_type), id='db-cred-fields'),

        dbc.Row([
            dbc.Col(dbc.Button("Test Connection", id='test-conn-btn', color='primary'), width='auto'),
            dbc.Col(dbc.Button("Save Connection", id='save-conn-btn', color='success'), width='auto'),
            dbc.Col(dbc.Input(id='save-conn-name', placeholder='Connection name (e.g. prod_db)', type='text'), width=4),
        ], className='mt-3 mb-3'),

        html.Div(id='conn-result', className='mb-3'),

        html.Hr(),

        html.H4("Saved Connections"),
        dbc.Row([
            dbc.Col(dcc.Dropdown(id='saved-connections-dropdown', options=[], placeholder='No saved connections yet'), width=6),
            dbc.Col(dbc.Button("Refresh", id='refresh-saved-btn'), width='auto'),
            dbc.Col(dbc.Button("Connect", id='connect-saved-btn', color='primary'), width='auto'),
        ], className='mb-3'),

        html.Div(id='saved-conn-result'),
    ], fluid=True)


@callback(Output('db-cred-fields', 'children'), [Input('db-type-dropdown', 'value')])
def render_credential_fields(db_type):
    # Delegate to the shared builder so layout and callback remain consistent.
    return build_credential_fields(db_type)


@callback(Output('conn-result', 'children'), [Input('test-conn-btn', 'n_clicks')],
          [State('cred-host', 'value'), State('cred-port', 'value'), State('cred-username', 'value'), State('cred-password', 'value'), State('cred-database-type', 'value')])
def test_connection(n_clicks, host, port, username, password, database_type):
    if not n_clicks:
        return ''
    mgr = get_credential_manager()
    creds = {'host': host, 'port': port, 'username': username, 'password': password, 'database_type': database_type}
    ok, msg = mgr.test_connection(creds)
    alert_color = 'success' if ok else 'danger'
    return dbc.Alert(msg, color=alert_color)


@callback(Output('conn-result', 'children'), [Input('save-conn-btn', 'n_clicks')],
          [State('save-conn-name', 'value'), State('cred-host', 'value'), State('cred-port', 'value'), State('cred-username', 'value'), State('cred-password', 'value'), State('cred-database-type', 'value')])
def save_connection(n_clicks, name, host, port, username, password, database_type):
    if not n_clicks:
        return ''
    if not name:
        return dbc.Alert('Please provide a name for the connection before saving.', color='warning')
    mgr = get_credential_manager()
    creds = {'host': host, 'port': port, 'username': username, 'password': password, 'database_type': database_type}
    try:
        mgr.save_credentials(name, creds, overwrite=False)
        return dbc.Alert(f"Saved credentials '{name}'", color='success')
    except Exception as e:
        return dbc.Alert(str(e), color='danger')


@callback(Output('saved-connections-dropdown', 'options'), [Input('refresh-saved-btn', 'n_clicks'), Input('url', 'pathname')])
def refresh_saved(n_clicks, pathname):
    mgr = get_credential_manager()
    items = mgr.list_credentials()
    options = [{'label': f"{i['name']} ({i.get('database_type','')})", 'value': i['name']} for i in items]
    return options


@callback(Output('saved-conn-result', 'children'), [Input('connect-saved-btn', 'n_clicks')], [State('saved-connections-dropdown', 'value')])
def connect_saved(n_clicks, selected_name):
    if not n_clicks:
        return ''
    if not selected_name:
        return dbc.Alert('Please select a saved connection to connect.', color='warning')
    mgr = get_credential_manager()
    try:
        creds = mgr.get_credentials(selected_name)
    except Exception as e:
        return dbc.Alert(str(e), color='danger')

    ok, msg = mgr.test_connection(creds)
    if not ok:
        return dbc.Alert(f"Connection failed: {msg}", color='danger')

    # Attempt to pull basic info about the DB (version or sample data)
    db_type = (creds.get('database_type') or '').lower()
    try:
        if db_type in ('postgres', 'postgresql'):
            import psycopg2
            conn = psycopg2.connect(host=creds['host'], port=int(creds['port']), user=creds['username'], password=creds['password'])
            cur = conn.cursor()
            cur.execute('SELECT version();')
            version = cur.fetchone()
            cur.close()
            conn.close()
            return dbc.Alert(f"Connected. Postgres version: {version[0]}", color='success')

        if db_type in ('mysql',):
            import mysql.connector
            conn = mysql.connector.connect(host=creds['host'], port=int(creds['port']), user=creds['username'], password=creds['password'])
            cur = conn.cursor()
            cur.execute('SELECT VERSION();')
            version = cur.fetchone()
            cur.close()
            conn.close()
            return dbc.Alert(f"Connected. MySQL version: {version[0]}", color='success')

        if db_type in ('mongodb', 'mongo'):
            from pymongo import MongoClient
            client = MongoClient(host=creds['host'], port=int(creds['port']), serverSelectionTimeoutMS=5000)
            info = client.server_info()
            client.close()
            return dbc.Alert(f"Connected. MongoDB version: {info.get('version')}", color='success')

        if db_type in ('cassandra',):
            from cassandra.cluster import Cluster
            cluster = Cluster([creds['host']], port=int(creds['port']))
            session = cluster.connect()
            rows = session.execute("SELECT release_version FROM system.local")
            ver = None
            for r in rows:
                ver = getattr(r, 'release_version', None)
            session.shutdown()
            cluster.shutdown()
            return dbc.Alert(f"Connected. Cassandra version: {ver}", color='success')

        return dbc.Alert('Connected but no info available for this DB type', color='info')

    except Exception as e:
        return dbc.Alert(f"Error fetching DB info: {e}", color='danger')

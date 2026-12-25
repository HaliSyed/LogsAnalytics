from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider


def _session(cfg):
    auth_provider = None
    if cfg.get("username"):
        auth_provider = PlainTextAuthProvider(username=cfg["username"], password=cfg.get("password"))
    cluster = Cluster([cfg["host"]], port=cfg["port"], auth_provider=auth_provider)
    session = cluster.connect(cfg.get("keyspace"))
    return cluster, session


def test_connection(cfg):
    try:
        cluster, session = _session(cfg)
        session.execute("SELECT now() FROM system.local")
        cluster.shutdown()
        return {"ok": True}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def list_tables(cfg):
    cluster, session = _session(cfg)
    rows = session.execute("SELECT table_name FROM system_schema.tables WHERE keyspace_name=%s", (cfg.get("keyspace"),))
    tables = [r.table_name for r in rows]
    cluster.shutdown()
    return tables


def get_table_schema(cfg, table):
    cluster, session = _session(cfg)
    rows = session.execute(
        "SELECT column_name, type FROM system_schema.columns WHERE keyspace_name=%s AND table_name=%s",
        (cfg.get("keyspace"), table),
    )
    schema = [{"name": r.column_name, "type": r.type} for r in rows]
    cluster.shutdown()
    return schema


def fetch_logs(cfg, mapping, filters):
    cluster, session = _session(cfg)
    limit = int(filters.get("limit", 1000))
    ts_col = mapping.get("timestamp_column")
    msg_col = mapping.get("message_column")
    sev_col = mapping.get("severity_column")
    meta_cols = mapping.get("metadata_columns", [])
    cols = [ts_col, msg_col] + ([sev_col] if sev_col else []) + meta_cols
    cols = [c for c in cols if c]
    query = f"SELECT {', '.join(cols)} FROM {mapping.get('table')} LIMIT %s"
    rows = session.execute(query, (limit,))
    normalized = []
    for row in rows:
        rdict = row._asdict()
        normalized.append(
            {
                "timestamp": rdict.get(ts_col),
                "level": rdict.get(sev_col) if sev_col else None,
                "message": rdict.get(msg_col),
                "metadata": {k: rdict.get(k) for k in meta_cols},
            }
        )
    cluster.shutdown()
    return normalized

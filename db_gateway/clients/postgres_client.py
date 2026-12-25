import psycopg2
from psycopg2.extras import RealDictCursor


def _connect(cfg):
    return psycopg2.connect(
        host=cfg["host"],
        port=cfg["port"],
        user=cfg["username"],
        password=cfg.get("password"),
        dbname=cfg.get("database"),
    )


def test_connection(cfg):
    try:
        with _connect(cfg) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return {"ok": True}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def list_tables(cfg):
    with _connect(cfg) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
            return [r[0] for r in cur.fetchall()]


def get_table_schema(cfg, table):
    with _connect(cfg) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT column_name, data_type FROM information_schema.columns WHERE table_name=%s",
                (table,),
            )
            return [{"name": r[0], "type": r[1]} for r in cur.fetchall()]


def fetch_logs(cfg, mapping, filters):
    limit = int(filters.get("limit", 1000))
    ts_col = mapping.get("timestamp_column")
    msg_col = mapping.get("message_column")
    sev_col = mapping.get("severity_column")
    meta_cols = mapping.get("metadata_columns", [])
    cols = [ts_col, msg_col] + ([sev_col] if sev_col else []) + meta_cols
    cols = [c for c in cols if c]
    query = f"SELECT {', '.join(cols)} FROM {mapping.get('table_name')} LIMIT %s"
    with _connect(cfg) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, (limit,))
            rows = cur.fetchall()
    normalized = []
    for row in rows:
        normalized.append(
            {
                "timestamp": row.get(ts_col),
                "level": row.get(sev_col) if sev_col else None,
                "message": row.get(msg_col),
                "metadata": {k: row.get(k) for k in meta_cols},
            }
        )
    return normalized

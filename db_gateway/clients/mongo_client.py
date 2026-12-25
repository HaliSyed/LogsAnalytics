from pymongo import MongoClient


def _connect(cfg):
    uri = f"mongodb://{cfg['username']}:{cfg.get('password')}@{cfg['host']}:{cfg['port']}"
    return MongoClient(uri, serverSelectionTimeoutMS=3000)


def test_connection(cfg):
    try:
        client = _connect(cfg)
        client.admin.command("ping")
        client.close()
        return {"ok": True}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def list_tables(cfg):
    client = _connect(cfg)
    db = client[cfg.get("database")]
    colls = db.list_collection_names()
    client.close()
    return colls


def get_table_schema(cfg, collection):
    client = _connect(cfg)
    db = client[cfg.get("database")]
    coll = db[collection]
    sample = coll.find_one() or {}
    client.close()
    return [{"name": k, "type": type(v).__name__} for k, v in sample.items()]


def fetch_logs(cfg, mapping, filters):
    limit = int(filters.get("limit", 1000))
    client = _connect(cfg)
    db = client[mapping.get("database") or cfg.get("database")]
    coll = db[mapping.get("collection")]
    query = {}
    if filters.get("severity"):
        query[mapping.get("severity_path")] = filters["severity"]
    cursor = coll.find(query).limit(limit)
    ts_path = mapping.get("timestamp_path")
    msg_path = mapping.get("message_path")
    sev_path = mapping.get("severity_path")
    meta_paths = mapping.get("metadata_paths", [])
    normalized = []
    for doc in cursor:
        meta = {m: doc.get(m) for m in meta_paths}
        normalized.append(
            {
                "timestamp": doc.get(ts_path),
                "level": doc.get(sev_path) if sev_path else None,
                "message": doc.get(msg_path),
                "metadata": meta,
            }
        )
    client.close()
    return normalized

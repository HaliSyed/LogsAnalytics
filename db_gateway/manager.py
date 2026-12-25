import json
import uuid
from pathlib import Path
from typing import Dict, Any

from db_gateway import config
from db_gateway.crypto_utils import encrypt_secret, decrypt_secret
from db_gateway.clients import (
    postgres_client,
    mysql_client,
    mongo_client,
    cassandra_client,
)


def _load_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text())
    except Exception:
        return {}


def _save_json(path: Path, data: Dict[str, Any]):
    path.write_text(json.dumps(data, indent=2))


def create_profile(body: Dict[str, Any]) -> str:
    profiles = _load_json(config.PROFILES_PATH)
    profile_id = str(uuid.uuid4())
    body = dict(body)
    password = body.pop("password", "")
    body["password_enc"] = encrypt_secret(password) if password else ""
    profiles[profile_id] = body
    _save_json(config.PROFILES_PATH, profiles)
    return profile_id


def list_profiles():
    profiles = _load_json(config.PROFILES_PATH)
    safe = []
    for pid, pdata in profiles.items():
        safe.append(
            {
                "profile_id": pid,
                "engine": pdata.get("engine"),
                "host": pdata.get("host"),
                "port": pdata.get("port"),
                "username": pdata.get("username"),
                "database": pdata.get("database"),
                "keyspace": pdata.get("keyspace"),
            }
        )
    return safe


def get_profile(profile_id: str) -> Dict[str, Any]:
    profiles = _load_json(config.PROFILES_PATH)
    pdata = profiles.get(profile_id)
    if not pdata:
        return {}
    pdata = dict(pdata)
    pwd_enc = pdata.pop("password_enc", "")
    if pwd_enc:
        pdata["password"] = decrypt_secret(pwd_enc)
    return pdata


def save_mapping(profile_id: str, mapping: Dict[str, Any]):
    mappings = _load_json(config.MAPPINGS_PATH)
    mappings[profile_id] = mapping
    _save_json(config.MAPPINGS_PATH, mappings)


def get_mapping(profile_id: str) -> Dict[str, Any]:
    mappings = _load_json(config.MAPPINGS_PATH)
    return mappings.get(profile_id, {})


def _get_client(engine: str):
    if engine == "postgres":
        return postgres_client
    if engine == "mysql":
        return mysql_client
    if engine == "mongo":
        return mongo_client
    if engine in ("cassandra", "scylla"):
        return cassandra_client
    raise ValueError("Unsupported engine")


def test_connection(config_body: Dict[str, Any]):
    client = _get_client(config_body["engine"])
    return client.test_connection(config_body)


def list_tables(profile_id: str):
    cfg = get_profile(profile_id)
    client = _get_client(cfg["engine"])
    return client.list_tables(cfg)


def get_schema(profile_id: str, table: str):
    cfg = get_profile(profile_id)
    client = _get_client(cfg["engine"])
    return client.get_table_schema(cfg, table)


def fetch_logs(profile_id: str, filters: Dict[str, Any]):
    cfg = get_profile(profile_id)
    mapping = get_mapping(profile_id)
    client = _get_client(cfg["engine"])
    return client.fetch_logs(cfg, mapping, filters)

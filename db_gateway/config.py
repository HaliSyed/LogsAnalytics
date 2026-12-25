import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = BASE_DIR / "storage"
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

PROFILES_PATH = STORAGE_DIR / "profiles.json"
MAPPINGS_PATH = STORAGE_DIR / "mappings.json"

DB_GATEWAY_HOST = os.environ.get("DB_GATEWAY_HOST", "0.0.0.0")
DB_GATEWAY_PORT = int(os.environ.get("DB_GATEWAY_PORT", "9000"))

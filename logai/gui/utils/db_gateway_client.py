"""
HTTP client utilities for the db_gateway microservice.
Each helper returns parsed JSON or an error dict.
"""

import logging
import os
from typing import Any, Dict, Optional

import requests

log = logging.getLogger(__name__)


def _gateway_url() -> str:
    return os.getenv("DB_GATEWAY_URL", "http://localhost:9000").rstrip("/")


def _handle_response(resp: requests.Response) -> Dict[str, Any]:
    try:
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:  # noqa: BLE001
        log.warning("db_gateway request failed: %s", exc)
        try:
            return resp.json()
        except Exception:  # noqa: BLE001
            return {"ok": False, "message": str(exc)}


def test_connection(payload: Dict[str, Any]) -> Dict[str, Any]:
    try:
        resp = requests.post(f"{_gateway_url()}/profiles/test", json=payload, timeout=10)
        return _handle_response(resp)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": str(exc)}


def create_profile(payload: Dict[str, Any]) -> Dict[str, Any]:
    try:
        resp = requests.post(f"{_gateway_url()}/profiles", json=payload, timeout=10)
        return _handle_response(resp)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": str(exc)}


def list_profiles() -> Dict[str, Any]:
    try:
        resp = requests.get(f"{_gateway_url()}/profiles", timeout=10)
        return _handle_response(resp)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": str(exc)}


def list_tables(profile_id: str) -> Dict[str, Any]:
    try:
        resp = requests.get(f"{_gateway_url()}/profiles/{profile_id}/tables", timeout=10)
        return _handle_response(resp)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": str(exc)}


def get_schema(profile_id: str, name: str) -> Dict[str, Any]:
    try:
        resp = requests.get(
            f"{_gateway_url()}/profiles/{profile_id}/schema", params={"name": name}, timeout=10
        )
        return _handle_response(resp)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": str(exc)}


def save_mapping(profile_id: str, mapping: Dict[str, Any]) -> Dict[str, Any]:
    try:
        resp = requests.post(
            f"{_gateway_url()}/profiles/{profile_id}/mapping", json=mapping, timeout=10
        )
        return _handle_response(resp)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": str(exc)}


def get_mapping(profile_id: str) -> Dict[str, Any]:
    try:
        resp = requests.get(f"{_gateway_url()}/profiles/{profile_id}/mapping", timeout=10)
        return _handle_response(resp)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": str(exc)}


def fetch_logs(profile_id: str, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    try:
        resp = requests.post(
            f"{_gateway_url()}/profiles/{profile_id}/logs", json=filters or {}, timeout=20
        )
        return _handle_response(resp)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": str(exc)}

"""
Telemetry log validator and lightweight decoders for Teltonika / Ruptela / ECO5.
This module streams log files line-by-line, extracts embedded JSON, validates AVL
hex payloads, detects protocol, and runs non-crashing decoder stubs.
"""

__all__ = ["process_log_line", "validate_telemetry_log"]

import json
import re
from typing import Dict, List, Tuple, Optional
import os

from logai.gui.utils.decoder_safe import (
    decode_teltonika,
    decode_ruptela,
    decode_eco5,
    decode_unknown,
)


HEX_RE = re.compile(r"^[0-9A-F]+$")
JSON_RE = re.compile(r"\{.*?\}")
LOGAI_DEBUG_PATH = os.environ.get(
    "LOGAI_DEBUG_LOG", os.path.join(os.path.expanduser("~"), "logai-data", "errorlogs", "logai_debug.log")
)
json_metrics = {
    "total_lines": 0,
    "json_found": 0,
    "json_success": 0,
    "json_stringified_success": 0,
    "json_failed": 0,
    "empty_json_blocks": 0,
    "non_json_lines": 0,
}


def _debug_log(message: str):
    try:
        os.makedirs(os.path.dirname(LOGAI_DEBUG_PATH), exist_ok=True)
        with open(LOGAI_DEBUG_PATH, "a", encoding="utf-8") as fp:
            fp.write(message + "\n")
    except Exception:
        pass


def clean_json_candidate(c: str) -> str:
    """
    Cleans a JSON fragment extracted from a messy log line.
    Handles:
      - JSON inside quotes
      - Escaped quotes
      - Trailing garbage after the closing brace
      - Cassandra error suffixes
    """

    # Remove trailing garbage such as }"- or }%BadMapError
    if "}-" in c:
        c = c.split("}-")[0] + "}"
    if "}% " in c:
        c = c.split("}%")[0] + "}"

    # Remove any trailing garbage after a correct ending brace
    if "}" in c:
        c = c[:c.rfind("}") + 1]

    c = c.strip()

    # If wrapped in quotes like "{...}"
    if c.startswith('"') and c.endswith('"'):
        c = c[1:-1]

    # Unescape inner JSON string
    c = c.replace('\\"', '"')

    return c


def extract_json_block(line: str):
    """
    Extracts embedded JSON or stringified JSON from messy log lines.
    Returns (json_obj, None) or (None, reason).
    """

    if not line or not isinstance(line, str):
        return None, "empty_line"

    # Normalize unicode colon
    line = line.replace("\uFF1A", ":")

    # Find ALL JSON-like blocks
    candidates = JSON_RE.findall(line)
    extract_json_block.last_found_candidates = bool(candidates)
    extract_json_block.last_used_stringified = None
    if not candidates:
        return None, "no_json_found"

    # Remove empty {}
    candidates = [c for c in candidates if c.strip() != "{}"]
    if not candidates:
        return None, "no_json_found"

    # Smart scoring: choose the most likely telemetry JSON block
    def score(c):
        s = c
        sc = 0
        if '\\"' in s: sc += 10        # JSON-as-string
        if "avl" in s: sc += 20        # AVL payloads
        if "imei" in s: sc += 20
        if "protocol" in s: sc += 10
        if len(s) > 20: sc += 2
        return -sc

    candidates.sort(key=score)

    # Try each candidate
    for c in candidates:
        cleaned = clean_json_candidate(c)

        # 1) Try normal JSON decoding
        try:
            obj = json.loads(cleaned)
            if isinstance(obj, dict):
                extract_json_block.last_used_stringified = False
                return obj, None
        except Exception:
            pass

        # 2) Try decoding stringified JSON
        try:
            inner = json.loads(cleaned)
            if isinstance(inner, str):
                obj2 = json.loads(inner)
                if isinstance(obj2, dict):
                    extract_json_block.last_used_stringified = True
                    return obj2, None
        except Exception:
            pass

    return None, "invalid_json"


def normalize_and_validate_hex(avl_data: str) -> Tuple[bool, Optional[str], str]:
    """
    Normalize (strip, uppercase) and validate hex string.
    Returns (is_valid, normalized_hex_or_None, reason).
    """
    if avl_data is None:
        return False, None, "avl_data missing"
    cleaned = avl_data.strip().replace(" ", "").upper()
    if not cleaned:
        return False, None, "empty avl_data"
    if not HEX_RE.match(cleaned):
        return False, None, "invalid hex characters"
    return True, cleaned, ""


def detect_protocol(avl_hex: str, tracker_type: str) -> str:
    """
    Detect protocol based on tracker_type and hex header.
    Returns one of: teltonika, teltonika_ltm, eco5, ruptela, unknown
    """
    ttype = (tracker_type or "").lower()
    if ttype == "trace5":
        return "teltonika"
    if ttype == "trace5ltm":
        return "teltonika_ltm"
    if ttype == "eco5" or "eco5" in ttype:
        return "eco5"
    if avl_hex.startswith("00000000"):
        return "ruptela"
    return "unknown"


def detect_protocol_from_hex_only(avl_hex: str) -> str:
    """
    Protocol heuristic when only hex is available.
    """
    if avl_hex.startswith("00000000"):
        return "ruptela"
    # Default fallback to teltonika if it doesn't look like ruptela.
    return "teltonika"


def decode_by_protocol(protocol: str, avl_hex: str, imei: str) -> dict:
    if protocol == "teltonika":
        return decode_teltonika(avl_hex, imei)
    if protocol == "teltonika_ltm":
        return decode_teltonika(avl_hex, imei)
    if protocol == "eco5":
        return decode_eco5(avl_hex, imei)
    if protocol == "ruptela":
        return decode_ruptela(avl_hex, imei)
    return decode_unknown(avl_hex, imei)


def process_log_line(line: str, line_number: int) -> dict:
    """
    Unified JSON + HEX parser.
    Correctly handles:
      - Embedded JSON anywhere in the line
      - Escaped JSON strings
      - Full-width chars
      - Raw hex-only lines
      - Missing-field JSON
      - Safe decoding (never crashes)
    """
    result = {
        "line_number": line_number,
        "raw_line": line.strip(),
        "status": "",
        "reason": "",
        "imei": None,
        "tracker_type": None,
        "protocol_detected": None,
        "avl_hex": None,
        "decoded": None,
        "raw_line_type": None,
    }

    json_metrics["total_lines"] += 1

    line_stripped = line.strip()
    if not line_stripped:
        result.update({"status": "empty", "raw_line_type": "empty"})
        return result

    # 1) ALWAYS TRY JSON FIRST
    json_obj, json_err = extract_json_block(line_stripped)
    if getattr(extract_json_block, "last_found_candidates", False):
        json_metrics["json_found"] += 1

    if json_obj is not None:
        # Valid JSON extracted
        result["raw_line_type"] = "json_log"
        result["tracker_type"] = str(json_obj.get("tracker_type")) if "tracker_type" in json_obj else None
        result["imei"] = str(json_obj.get("imei")) if "imei" in json_obj else None

        if json_obj == {}:
            json_metrics["empty_json_blocks"] += 1
            result.update({"status": "invalid_json", "reason": "empty_json"})
            return result

        avl_data = json_obj.get("avl_data")
        if avl_data is None or result["tracker_type"] is None or result["imei"] is None:
            missing = [k for k in ("avl_data", "imei", "tracker_type") if json_obj.get(k) is None]
            result.update({"status": "missing_fields", "reason": f"Missing fields: {', '.join(missing)}"})
            _debug_log(f"[line {line_number}] missing_fields: {missing} raw={line_stripped}")
            return result

        if getattr(extract_json_block, "last_used_stringified", False):
            json_metrics["json_stringified_success"] += 1
        else:
            json_metrics["json_success"] += 1

        # Validate hex
        ok_hex, normalized_hex, reason = normalize_and_validate_hex(str(avl_data))
        if not ok_hex:
            result.update({"status": "invalid_hex", "reason": reason})
            _debug_log(f"[line {line_number}] invalid_hex: {reason} raw={line_stripped}")
            return result

        result["avl_hex"] = normalized_hex

        protocol = detect_protocol(normalized_hex, result["tracker_type"])
        result["protocol_detected"] = protocol
        decoded = decode_by_protocol(protocol, normalized_hex, result["imei"])

        if decoded.get("error"):
            result.update({"status": "decoder_error", "reason": decoded.get("error")})
            _debug_log(f"[line {line_number}] decoder_error: {decoded.get('error')} raw={line_stripped}")
        else:
            result.update({"status": "decoded", "decoded": decoded, "avl_decoded": decoded})

        return result

    # 2) JSON failed — classify invalid JSON properly
    if json_err != "no_json_found":
        json_metrics["json_failed"] += 1
        result.update({"status": "invalid_json", "reason": json_err, "raw_line_type": "json_log"})
        _debug_log(f"[line {line_number}] invalid_json: {json_err} raw={line_stripped}")
        return result
    else:
        json_metrics["non_json_lines"] += 1

    # 3) Try RAW HEX-only
    ok_hex, normalized_hex, reason = normalize_and_validate_hex(line_stripped)
    if ok_hex:
        result["raw_line_type"] = "raw_hex"
        result["avl_hex"] = normalized_hex

        protocol = detect_protocol_from_hex_only(normalized_hex)
        result["protocol_detected"] = protocol

        decoded = decode_by_protocol(protocol, normalized_hex, None)
        if decoded.get("error"):
            result.update({"status": "decoder_error", "reason": decoded.get("error")})
            _debug_log(f"[line {line_number}] decoder_error: {decoded.get('error')} raw={line_stripped}")
        else:
            result.update({"status": "decoded", "decoded": decoded, "avl_decoded": decoded})
        return result

    # 4) Truly no JSON and not HEX
    result.update({"status": "no_json", "reason": "No JSON detected and not hex", "raw_line_type": "other"})
    _debug_log(f"[line {line_number}] no_json non-hex raw={line_stripped}")
    return result


def summarize_results(results: List[dict]) -> dict:
    summary = {
        "total_lines": len(results),
        "lines_with_json": 0,
        "lines_with_valid_json": 0,  # same as total - no_json - invalid_json
        "lines_with_valid_hex": 0,
        "lines_decoded": 0,
        "raw_hex_lines": 0,
        "raw_hex_decoded": 0,
        "invalid_json_count": 0,
        "invalid_hex_count": 0,
        "missing_fields_count": 0,
        "unknown_protocol_count": 0,
        "decoder_error_count": 0,
    }
    for r in results:
        status = r.get("status")
        if status != "no_json":
            summary["lines_with_json"] += 1
        if status not in ("no_json", "invalid_json"):
            summary["lines_with_valid_json"] += 1
        if r.get("raw_line_type") == "raw_hex":
            summary["raw_hex_lines"] += 1
        if status in ("invalid_json",):
            summary["invalid_json_count"] += 1
        if status == "invalid_hex":
            summary["invalid_hex_count"] += 1
        if status == "missing_fields":
            summary["missing_fields_count"] += 1
        if status == "unknown_protocol":
            summary["unknown_protocol_count"] += 1
        if status == "decoder_error":
            summary["decoder_error_count"] += 1
        if status == "decoded":
            summary["lines_decoded"] += 1
            summary["lines_with_valid_hex"] += 1
            if r.get("raw_line_type") == "raw_hex":
                summary["raw_hex_decoded"] += 1
        elif status not in ("no_json", "invalid_json", "missing_fields", "unknown_protocol", "decoder_error", "invalid_hex"):
            # statuses not decoded but passed hex validation still count
            if r.get("avl_hex"):
                summary["lines_with_valid_hex"] += 1
    return summary


def validate_telemetry_log(path: str, max_lines: int = 10000) -> dict:
    """
    Stream a log file and validate all lines. Returns dict with summary and results.
    """
    results: List[dict] = []
    for k in json_metrics:
        json_metrics[k] = 0
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            for idx, line in enumerate(handle, start=1):
                if idx > max_lines:
                    break
                res = process_log_line(line, idx)
                results.append(res)
    except FileNotFoundError:
        return {"summary": {"error": f"File not found: {path}"}, "results": []}
    except Exception as exc:
        return {"summary": {"error": f"Failed to read file: {exc}"}, "results": []}

    summary = summarize_results(results)
    return {"summary": summary, "results": results, "metrics": dict(json_metrics)}


def _demo_run(path: str):
    report = validate_telemetry_log(path, max_lines=1000)
    print("Summary:", json.dumps(report.get("summary", {}), indent=2))
    sample = report.get("results", [])[:5]
    print("Sample results:", json.dumps(sample, indent=2))


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m gui.utils.telemetry_parser /path/to/log")
        sys.exit(1)
    _demo_run(sys.argv[1])
__all__ = ["process_log_line", "validate_telemetry_log"]

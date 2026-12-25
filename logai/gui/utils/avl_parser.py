import datetime
from typing import Any, Dict, List, Tuple


def parse_teltonika(buffer: bytes) -> Dict[str, Any]:
    result: Dict[str, Any] = {"protocol": "teltonika", "records": []}
    if len(buffer) < 15:
        raise ValueError("Buffer too short for Teltonika Codec 8/8E.")

    # Skip preamble (4 bytes)
    offset = 4
    data_length = int.from_bytes(buffer[offset : offset + 4], "big")
    offset += 4
    codec_id = buffer[offset]
    offset += 1
    is_codec8e = codec_id == 0x8E

    num_records = buffer[offset]
    offset += 1
    for _ in range(num_records):
        rec, offset = _parse_teltonika_record(buffer, offset, is_codec8e)
        result["records"].append(rec)

    result["data_length"] = data_length
    result["codec_id"] = hex(codec_id)
    result["record_count"] = num_records
    return result


def _parse_teltonika_record(buf: bytes, offset: int, is_codec8e: bool) -> Tuple[Dict[str, Any], int]:
    rec: Dict[str, Any] = {}
    ts = int.from_bytes(buf[offset : offset + 8], "big")
    rec["timestamp_ms"] = ts
    rec["timestamp"] = datetime.datetime.utcfromtimestamp(ts / 1000).isoformat()
    offset += 8

    rec["priority"] = buf[offset]
    offset += 1

    lon_raw = int.from_bytes(buf[offset : offset + 4], "big", signed=True)
    offset += 4
    lat_raw = int.from_bytes(buf[offset : offset + 4], "big", signed=True)
    offset += 4
    alt = int.from_bytes(buf[offset : offset + 2], "big", signed=True)
    offset += 2
    angle = int.from_bytes(buf[offset : offset + 2], "big")
    offset += 2
    sats = buf[offset]
    offset += 1
    speed = int.from_bytes(buf[offset : offset + 2], "big")
    offset += 2
    rec["gps"] = {
        "lon": lon_raw / 10_000_000,
        "lat": lat_raw / 10_000_000,
        "alt": alt,
        "angle": angle,
        "satellites": sats,
        "speed_kph": speed,
    }

    # Event/io parsing (summaries only)
    event_id = int.from_bytes(buf[offset : offset + (2 if is_codec8e else 1)], "big")
    offset += 2 if is_codec8e else 1
    total_io = int.from_bytes(buf[offset : offset + (2 if is_codec8e else 1)], "big")
    offset += 2 if is_codec8e else 1
    rec["event_id"] = event_id
    rec["io_count"] = total_io

    for size in (1, 2, 4, 8):
        count = int.from_bytes(buf[offset : offset + (2 if is_codec8e else 1)], "big")
        offset += 2 if is_codec8e else 1
        offset += count * ((2 if is_codec8e else 1) + size)

    if is_codec8e:
        nx_count = int.from_bytes(buf[offset : offset + 2], "big")
        offset += 2
        for _ in range(nx_count):
            offset += 2  # id
            length = int.from_bytes(buf[offset : offset + 2], "big")
            offset += 2 + length

    return rec, offset


def parse_ruptela(buf: bytes) -> Dict[str, Any]:
    result: Dict[str, Any] = {"protocol": "ruptela", "records": []}
    if len(buf) < 14:
        raise ValueError("Buffer too short for Ruptela.")

    offset = 0
    pkt_len = int.from_bytes(buf[offset : offset + 2], "big")
    offset += 2
    imei_hex = buf[offset : offset + 8].hex()
    offset += 8
    cmd = buf[offset]
    offset += 1
    result["packet_length"] = pkt_len
    result["imei"] = imei_hex
    result["command_id"] = hex(cmd)

    payload_len = pkt_len - 8 - 1 - 2
    records_left = buf[offset]
    offset += 1
    record_count = buf[offset]
    offset += 1
    result["records_left"] = records_left
    result["record_count"] = record_count

    for _ in range(record_count):
        rec, offset = _parse_ruptela_record(buf, offset)
        result["records"].append(rec)

    return result


def _parse_ruptela_record(buf: bytes, offset: int) -> Tuple[Dict[str, Any], int]:
    rec: Dict[str, Any] = {}
    ts_sec = int.from_bytes(buf[offset : offset + 4], "big")
    offset += 4
    rec["timestamp"] = datetime.datetime.utcfromtimestamp(ts_sec).isoformat()
    rec["timestamp_sec"] = ts_sec

    ts_ext = buf[offset]
    offset += 1
    rec_ext = buf[offset]
    offset += 1
    priority = buf[offset]
    offset += 1
    rec["priority"] = priority
    rec["timestamp_extension"] = ts_ext
    rec["record_extension"] = rec_ext

    lon_raw = int.from_bytes(buf[offset : offset + 4], "big", signed=True)
    offset += 4
    lat_raw = int.from_bytes(buf[offset : offset + 4], "big", signed=True)
    offset += 4
    alt = int.from_bytes(buf[offset : offset + 2], "big", signed=True)
    offset += 2
    angle_raw = int.from_bytes(buf[offset : offset + 2], "big")
    offset += 2
    sats = buf[offset]
    offset += 1
    speed = int.from_bytes(buf[offset : offset + 2], "big")
    offset += 2
    hdop = buf[offset] / 10
    offset += 1
    rec["gps"] = {
        "lon": lon_raw / 10_000_000,
        "lat": lat_raw / 10_000_000,
        "alt": alt,
        "angle": angle_raw / 100,
        "satellites": sats,
        "speed_kph": speed,
        "hdop": hdop,
    }

    # IO parsing summary
    event_id = buf[offset]
    offset += 1
    rec["event_id"] = event_id
    for size in (1, 2, 4, 8):
        cnt = buf[offset]
        offset += 1
        offset += cnt * (2 + size)

    return rec, offset


def parse_avl_hex(hex_str: str) -> Dict[str, Any]:
    raw = hex_str or ""
    # Keep only hex characters to tolerate noise.
    cleaned = "".join(ch for ch in raw if ch.lower() in "0123456789abcdef")
    # Some inputs may include trailing quotes/backslashes; already removed by filter.
    # Ensure even length for fromhex
    if len(cleaned) % 2 == 1:
        cleaned = cleaned[:-1]
    if not cleaned:
        raise ValueError("No hex content found after sanitizing input.")
    try:
        buf = bytes.fromhex(cleaned)
    except Exception as exc:
        raise ValueError(f"Failed to parse hex payload: {exc}")
    # Heuristic: Teltonika has 4-byte preamble zeros and codec 0x08/0x8E at position 8.
    if len(buf) > 10 and buf[:4] == b"\x00\x00\x00\x00" and buf[8] in (0x08, 0x8E):
        return parse_teltonika(buf)
    # Otherwise try Ruptela
    return parse_ruptela(buf)

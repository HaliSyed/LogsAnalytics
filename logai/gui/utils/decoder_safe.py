def safe_hex_to_bytes(avl_hex: str):
    """Convert hex to bytes safely."""
    if not avl_hex:
        return None, "empty_hex"
    try:
        b = bytes.fromhex(avl_hex)
        return b, None
    except Exception as e:
        return None, f"hex_decode_failed: {e}"


def safe_metadata_only(binary: bytes):
    """
    Guaranteed-safe metadata extractor.
    NEVER indexes, NEVER assumes structure.
    Returns only length + first few bytes.
    """
    if binary is None:
        return {"error": "binary_none"}

    sample = binary[:16].hex().upper()
    return {
        "frame_length": len(binary),
        "header_sample": sample,
    }


def decode_teltonika(avl_hex: str, imei: str):
    """Safe Teltonika decoder with minimal AVL parsing (Codec8/8E style)."""
    b, err = safe_hex_to_bytes(avl_hex)
    if err:
        return {"error": err, "imei": imei}

    meta = safe_metadata_only(b)
    meta.update({"protocol": "teltonika", "imei": imei, "decoded": False})

    try:
        # Teltonika codec 8/8E basic structure:
        # 4B preamble(0), 4B data length, 1B codec, 1B n_records, [records], 1B n_records_end, 4B crc
        import struct

        if len(b) < 12:
            meta["error"] = "packet too short for teltonika"
            return meta

        offset = 4  # skip preamble
        data_length = struct.unpack(">I", b[offset : offset + 4])[0]
        offset += 4
        codec = b[offset]
        offset += 1
        n_records = b[offset]
        offset += 1

        records = []
        for _ in range(min(n_records, 3)):  # sample up to 3 records for safety
            if offset + 15 > len(b):
                break
            # timestamp (8B), priority(1)
            ts = struct.unpack(">Q", b[offset : offset + 8])[0]
            offset += 8
            priority = b[offset]
            offset += 1
            # GPS: lon, lat, altitude, angle, satellites, speed
            if offset + 15 > len(b):
                break
            lon_raw = struct.unpack(">i", b[offset : offset + 4])[0]
            lat_raw = struct.unpack(">i", b[offset + 4 : offset + 8])[0]
            alt = struct.unpack(">h", b[offset + 8 : offset + 10])[0]
            angle = struct.unpack(">H", b[offset + 10 : offset + 12])[0]
            sats = b[offset + 12]
            speed = struct.unpack(">H", b[offset + 13 : offset + 15])[0]
            offset += 15

            gps = {
                "longitude": lon_raw / 10_000_000,
                "latitude": lat_raw / 10_000_000,
                "altitude": alt,
                "angle": angle,
                "satellites": sats,
                "speed": speed,
            }

            # IO element: event_id(1), total_io(1), counts per size
            if offset >= len(b):
                break
            event_id = b[offset]
            offset += 1
            if offset >= len(b):
                break
            total_io = b[offset]
            offset += 1
            io_map = {}
            for size in (1, 2, 4, 8):
                if offset >= len(b):
                    break
                count = b[offset]
                offset += 1
                for _ in range(count):
                    if offset + 1 + size > len(b):
                        break
                    io_id = b[offset]
                    offset += 1
                    raw_val = b[offset : offset + size]
                    offset += size
                    if size == 1:
                        val = raw_val[0]
                    elif size == 2:
                        val = struct.unpack(">H", raw_val)[0]
                    elif size == 4:
                        val = struct.unpack(">I", raw_val)[0]
                    else:
                        val = int.from_bytes(raw_val, "big")
                    io_map[str(io_id)] = val

            records.append(
                {
                    "timestamp_ms": ts,
                    "priority": priority,
                    "event_id": event_id,
                    "gps": gps,
                    "io": io_map,
                }
            )

        meta.update({"decoded": True, "codec": codec, "records": records, "record_count": len(records)})
    except Exception as e:
        meta["error"] = f"decode_failed: {e}"

    return meta


def decode_ruptela(avl_hex: str, imei: str):
    """Safe Ruptela decoder with minimal R-TLV parsing."""
    b, err = safe_hex_to_bytes(avl_hex)
    if err:
        return {"error": err, "imei": imei}

    meta = safe_metadata_only(b)
    meta.update({"protocol": "ruptela", "imei": imei, "decoded": False})

    try:
        import struct

        if len(b) < 6:
            meta["error"] = "packet too short for ruptela"
            return meta

        packet_len = struct.unpack(">H", b[0:2])[0]
        if packet_len + 2 > len(b):
            meta["warning"] = "declared length larger than buffer"

        offset = 2
        # IMEI is 8 bytes BCD
        if offset + 8 <= len(b):
            imei_hex = b[offset : offset + 8].hex()
            meta["imei_bcd"] = imei_hex
            offset += 8
        if offset >= len(b):
            return meta
        command_id = b[offset]
        offset += 1

        records = []
        if offset < len(b):
            # records_left (1), n_records (1)
            records_left = b[offset]
            offset += 1
            if offset >= len(b):
                meta["records_left"] = records_left
                return meta
            n_records = b[offset]
            offset += 1
            meta["records_left"] = records_left
            meta["record_count"] = n_records

            for _ in range(min(n_records, 3)):
                if offset + 15 > len(b):
                    break
                ts = struct.unpack(">I", b[offset : offset + 4])[0]
                offset += 4
                ts_ext = b[offset]
                offset += 1
                rec_ext = b[offset]
                offset += 1
                priority = b[offset]
                offset += 1
                lon_raw = struct.unpack(">i", b[offset : offset + 4])[0]
                lat_raw = struct.unpack(">i", b[offset + 4 : offset + 8])[0]
                offset += 8
                alt = struct.unpack(">h", b[offset : offset + 2])[0]
                angle_raw = struct.unpack(">H", b[offset + 2 : offset + 4])[0]
                sats = b[offset + 4]
                speed = struct.unpack(">H", b[offset + 5 : offset + 7])[0]
                hdop = b[offset + 7]
                offset += 8
                gps = {
                    "longitude": lon_raw / 10_000_000,
                    "latitude": lat_raw / 10_000_000,
                    "altitude": alt,
                    "angle": angle_raw / 100,
                    "satellites": sats,
                    "speed": speed,
                    "hdop": hdop / 10,
                }
                event_id = b[offset] if offset < len(b) else None
                offset += 1
                io = {}
                for size in (1, 2, 4, 8):
                    if offset >= len(b):
                        break
                    count = b[offset]
                    offset += 1
                    for _ in range(count):
                        if offset + (2 if command_id == 0x44 else 1) + size > len(b):
                            break
                        if command_id == 0x44:
                            io_id = struct.unpack(">H", b[offset : offset + 2])[0]
                            offset += 2
                        else:
                            io_id = b[offset]
                            offset += 1
                        raw_val = b[offset : offset + size]
                        offset += size
                        if size == 1:
                            val = raw_val[0]
                        elif size == 2:
                            val = struct.unpack(">H", raw_val)[0]
                        elif size == 4:
                            val = struct.unpack(">I", raw_val)[0]
                        else:
                            val = int.from_bytes(raw_val, "big")
                        io[str(io_id)] = val
                records.append(
                    {
                        "timestamp": ts,
                        "timestamp_extension": ts_ext,
                        "priority": priority,
                        "gps": gps,
                        "event_id": event_id,
                        "io": io,
                    }
                )

        meta.update({"decoded": True, "command_id": command_id, "records": records})
    except Exception as e:
        meta["error"] = f"decode_failed: {e}"

    return meta


def decode_eco5(avl_hex: str, imei: str):
    """Safe ECO5 decoder stub with minimal GPS extraction if present."""
    b, err = safe_hex_to_bytes(avl_hex)
    if err:
        return {"error": err, "imei": imei}

    meta = safe_metadata_only(b)
    meta.update({"protocol": "eco5", "imei": imei, "decoded": False})

    try:
        import struct

        if len(b) >= 16:
            # heuristic: treat first 4 bytes as lon, next 4 as lat in 1e7 scale
            lon = struct.unpack(">i", b[0:4])[0] / 10_000_000
            lat = struct.unpack(">i", b[4:8])[0] / 10_000_000
            speed = struct.unpack(">H", b[8:10])[0]
            angle = struct.unpack(">H", b[10:12])[0]
            sats = b[12]
            meta.update(
                {
                    "decoded": True,
                    "record": {
                        "gps": {
                            "longitude": lon,
                            "latitude": lat,
                            "speed": speed,
                            "angle": angle,
                            "satellites": sats,
                        }
                    },
                }
            )
        else:
            meta["warning"] = "insufficient length for eco5 decode"
    except Exception as e:
        meta["error"] = f"decode_failed: {e}"

    return meta


def decode_unknown(avl_hex: str, imei: str):
    """Fallback decoder."""
    b, err = safe_hex_to_bytes(avl_hex)
    if err:
        return {"error": err, "imei": imei}

    meta = safe_metadata_only(b)
    meta["protocol"] = "unknown"
    meta["imei"] = imei
    meta["decoded"] = False
    return meta

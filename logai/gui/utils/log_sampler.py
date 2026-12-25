import os
from typing import List, Dict


def _detect_log_type(lines: List[str]) -> str:
    sample = "\n".join(lines).lower()

    if "rabbit" in sample or "amqp" in sample or "rabbitmq" in sample:
        return "RabbitMQ"

    if sample.startswith("[") or "kernel" in sample or "dmesg" in sample:
        return "dmesg"

    telemetry_tokens = ["telemetry", "engine", "sensor", "rpm", "throttle"]
    if any(token in sample for token in telemetry_tokens):
        return "Engine telemetry"

    return "Unknown"


def _read_top_lines(path: str, limit: int) -> List[str]:
    lines: List[str] = []
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        for idx, line in enumerate(handle):
            lines.append(line.rstrip("\n"))
            if idx + 1 >= limit:
                break
    return lines


def inspect_folder(folder: str, filenames: List[str], limit: int = 20) -> List[Dict]:
    output: List[Dict] = []
    for name in filenames:
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            output.append(
                {
                    "file": name,
                    "detected_type": "Missing",
                    "preview": "File not found",
                    "line_count": 0,
                }
            )
            continue

        try:
            top_lines = _read_top_lines(path, limit)
        except Exception as exc:
            output.append(
                {
                    "file": name,
                    "detected_type": "Error",
                    "preview": f"Failed to read file: {exc}",
                    "line_count": 0,
                }
            )
            continue

        detected_type = _detect_log_type(top_lines)
        preview = "\n".join(top_lines)

        output.append(
            {
                "file": name,
                "detected_type": detected_type,
                "preview": preview,
                "line_count": len(top_lines),
            }
        )

    return output

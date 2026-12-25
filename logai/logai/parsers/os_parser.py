"""
OS log parser and analytics for syslog/dmesg/auth-like logs.

Provides:
- Automatic log type detection
- Per-line parsing (timestamp, severity, service, pid, message)
- Security and kernel event extraction
- Simple anomaly heuristics
"""
import gzip
import io
import re
from collections import Counter, defaultdict
from datetime import datetime
from typing import Iterable, Dict, Any, List

# Regex patterns
SYSLOG_RE = re.compile(
    r"^(?P<ts>[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+(?P<host>\S+)\s+(?P<service>[\w\-/\.]+)(?:\[(?P<pid>\d+)\])?:\s*(?P<msg>.+)$"
)
DMESG_RE = re.compile(r"^\[\s*(?P<secs>\d+\.\d+)\]\s+(?P<msg>.+)$")
GENERIC_TS_RE = re.compile(
    # Fractional seconds (",123" or ".123") and a "Z" or "+04:00" zone are optional.
    r"^(?P<ts>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?(?:Z|[+-]\d{2}:?\d{2})?)(?:\s+(?P<rest>.*))?"
)

SEVERITY_KEYWORDS = {
    "crit": "CRIT",
    "panic": "CRIT",
    "fatal": "CRIT",
    "error": "ERROR",
    "err": "ERROR",
    "warn": "WARN",
    "warning": "WARN",
    "notice": "INFO",
    "info": "INFO",
    "debug": "DEBUG",
}


def _infer_severity(msg: str) -> str:
    m = msg.lower()
    for key, sev in SEVERITY_KEYWORDS.items():
        if key in m:
            return sev
    return "INFO"


def _detect_log_type(line: str) -> str:
    if DMESG_RE.match(line):
        return "dmesg"
    if SYSLOG_RE.match(line):
        msg = SYSLOG_RE.match(line).group("msg")
        if "sshd" in msg or "Failed password" in msg:
            return "auth"
        return "syslog"
    if "journal" in line.lower():
        return "journal"
    return "generic"


def _parse_line(line: str) -> Dict[str, Any]:
    line = line.rstrip("\n")
    if not line:
        return {}
    m = SYSLOG_RE.match(line)
    if m:
        ts_raw = m.group("ts")
        try:
            ts = datetime.strptime(ts_raw, "%b %d %H:%M:%S").replace(year=datetime.now().year)
        except Exception:
            ts = None
        msg = m.group("msg")
        service = m.group("service")
        pid = m.group("pid")
        severity = _infer_severity(msg)
        return {
            "timestamp": ts,
            "timestamp_raw": ts_raw,
            "severity": severity,
            "service": service,
            "pid": pid,
            "message": msg,
            "log_type": _detect_log_type(line),
        }
    m = DMESG_RE.match(line)
    if m:
        msg = m.group("msg")
        severity = _infer_severity(msg)
        return {
            "timestamp": None,
            "timestamp_raw": m.group("secs"),
            "severity": severity,
            "service": "kernel",
            "pid": None,
            "message": msg,
            "log_type": "dmesg",
        }
    m = GENERIC_TS_RE.match(line)
    if m:
        ts_raw = m.group("ts")
        ts = None
        try:
            ts = datetime.fromisoformat(ts_raw.replace(",", ".").replace("Z", "+00:00"))
        except Exception:
            pass
        rest = m.group("rest") or ""
        severity = _infer_severity(rest)
        return {
            "timestamp": ts,
            "timestamp_raw": ts_raw,
            "severity": severity,
            "service": None,
            "pid": None,
            "message": rest,
            "log_type": "generic",
        }
    return {
        "timestamp": None,
        "timestamp_raw": None,
        "severity": _infer_severity(line),
        "service": None,
        "pid": None,
        "message": line,
        "log_type": "generic",
    }


def _stream_lines_from_content(content: bytes, filename: str) -> Iterable[str]:
    if filename.endswith(".gz"):
        with gzip.GzipFile(fileobj=io.BytesIO(content)) as gz:
            for line in gz:
                yield line.decode("utf-8", errors="replace")
    else:
        for line in io.BytesIO(content).read().decode("utf-8", errors="replace").splitlines():
            yield line


def parse_os_logs_from_bytes(blobs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    blobs: list of dicts {content: bytes, filename: str}
    """
    lines: List[str] = []
    for blob in blobs:
        lines.extend(list(_stream_lines_from_content(blob["content"], blob.get("filename", ""))))
    return parse_os_logs(lines)


def parse_os_logs(lines: Iterable[str]) -> Dict[str, Any]:
    """
    Main parser entry: accepts an iterable of lines.
    """
    if isinstance(lines, str):
        lines = lines.splitlines()

    parsed: List[Dict[str, Any]] = []
    for line in lines:
        info = _parse_line(line)
        if info:
            parsed.append(info)

    severity_counts = Counter(p.get("severity", "INFO") for p in parsed)
    services = Counter(p.get("service", "unknown") or "unknown" for p in parsed)

    errors_over_time = defaultdict(int)
    for p in parsed:
        if p.get("severity") in ("ERROR", "CRIT"):
            ts = p.get("timestamp")
            if ts:
                bucket = ts.replace(minute=0, second=0, microsecond=0)
                errors_over_time[bucket] += 1

    security_events = [p for p in parsed if p.get("service") and "ssh" in p.get("service", "").lower() or "failed password" in p.get("message", "").lower() or "sudo" in p.get("message", "").lower()]
    kernel_events = [p for p in parsed if p.get("service") == "kernel" or "kernel" in (p.get("message") or "").lower()]

    anomalies = []
    if severity_counts.get("ERROR", 0) > 10:
        anomalies.append({"type": "spike_error", "details": f"High error volume: {severity_counts.get('ERROR')}"})
    if len(set(p.get("service") for p in parsed if p.get("service"))) > 20:
        anomalies.append({"type": "new_services", "details": "Many unique services detected"})

    summary = {
        "total_lines": len(parsed),
        "log_type": parsed[0]["log_type"] if parsed else "unknown",
        "unique_services": len(services),
    }

    return {
        "summary": summary,
        "severity_counts": severity_counts,
        "errors_over_time": errors_over_time,
        "top_services": services.most_common(10),
        "security_events": security_events[:50],
        "kernel_events": kernel_events[:50],
        "anomalies": anomalies,
        "raw": parsed[:500],
        "lines": parsed,
    }


def parse_os_logs_text(text: str) -> Dict[str, Any]:
    """
    Convenience wrapper that accepts raw text logs and splits into lines.
    """
    if text is None:
        return parse_os_logs([])
    return parse_os_logs(text.splitlines())

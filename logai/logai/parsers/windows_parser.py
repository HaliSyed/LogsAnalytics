"""
Windows event log parser and security analytics.

Reads Windows event logs in the formats they are usually exported in and
turns them into the same report shape as ``os_parser.parse_os_logs`` so the
GUI "OS Logs" tab can show them unchanged. On top of that it adds:

- a catalogue of security-relevant event IDs (logons, account and group
  changes, services, scheduled tasks, PowerShell, audit-log clearing), with
  MITRE ATT&CK technique IDs where the mapping is well established;
- rule-based detections (brute force, success after failures, log cleared,
  new service, new account, privileged group change, suspicious PowerShell,
  audit policy change, scheduled task, account lockout);
- an export to flat, Elastic Common Schema (ECS) style records, as a
  starting point for forwarding events to a SIEM.

Supported inputs:

- ``.evtx`` binary files (needs the optional ``python-evtx`` package);
- event XML, as written by ``wevtutil qe <log> /f:xml`` or ``Get-WinEvent``
  with ``ToXml()``;
- JSON or JSON Lines, as written by ``scripts/osscripts/collect_windows_events.ps1``
  or ``Get-WinEvent | ConvertTo-Json``;
- CSV saved from Event Viewer ("Save All Events As" > CSV).

Only the standard library is needed for XML, JSON and CSV.

Command line::

    python -m logai.parsers.windows_parser Security.evtx --jsonl out.jsonl
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Iterable, List, Optional

EVTX_MAGIC = b"ElfFile\x00"
EVENT_NS = "{http://schemas.microsoft.com/win/2004/08/events/event}"

# Windows "Level" field to the severities os_parser uses.
LEVEL_TO_SEVERITY = {
    0: "INFO",  # LogAlways
    1: "CRIT",  # Critical
    2: "ERROR",
    3: "WARN",
    4: "INFO",
    5: "DEBUG",  # Verbose
}
LEVEL_NAME_TO_SEVERITY = {
    "critical": "CRIT",
    "error": "ERROR",
    "warning": "WARN",
    "information": "INFO",
    "verbose": "DEBUG",
    "audit success": "INFO",
    "audit failure": "WARN",
}
AUDIT_FAILURE_KEYWORD = 0x0010000000000000

# Event IDs that matter for security monitoring. "attack" holds MITRE ATT&CK
# technique IDs only where the link is direct.
SECURITY_EVENTS: Dict[int, Dict[str, Any]] = {
    4624: {"name": "Successful logon", "category": "authentication", "attack": []},
    4625: {"name": "Failed logon", "category": "authentication", "attack": ["T1110"]},
    4634: {"name": "Logoff", "category": "authentication", "attack": []},
    4647: {"name": "User-initiated logoff", "category": "authentication", "attack": []},
    4648: {"name": "Logon with explicit credentials", "category": "authentication", "attack": []},
    4672: {"name": "Special privileges assigned to new logon", "category": "privilege", "attack": []},
    4688: {"name": "Process created", "category": "process", "attack": []},
    4697: {"name": "Service installed (Security log)", "category": "persistence", "attack": ["T1543.003"]},
    4698: {"name": "Scheduled task created", "category": "persistence", "attack": ["T1053.005"]},
    4719: {"name": "System audit policy changed", "category": "defense_evasion", "attack": ["T1562.002"]},
    4720: {"name": "User account created", "category": "account", "attack": ["T1136.001"]},
    4722: {"name": "User account enabled", "category": "account", "attack": []},
    4724: {"name": "Password reset attempt", "category": "account", "attack": ["T1098"]},
    4726: {"name": "User account deleted", "category": "account", "attack": []},
    4728: {"name": "Member added to global security group", "category": "account", "attack": ["T1098"]},
    4732: {"name": "Member added to local security group", "category": "account", "attack": ["T1098"]},
    4740: {"name": "User account locked out", "category": "authentication", "attack": []},
    4756: {"name": "Member added to universal security group", "category": "account", "attack": ["T1098"]},
    4776: {"name": "Credential validation (NTLM)", "category": "authentication", "attack": []},
    1102: {"name": "Security audit log cleared", "category": "defense_evasion", "attack": ["T1070.001"]},
    104: {"name": "Event log cleared", "category": "defense_evasion", "attack": ["T1070.001"]},
    7045: {"name": "Service installed", "category": "persistence", "attack": ["T1543.003"]},
    4104: {"name": "PowerShell script block logged", "category": "execution", "attack": ["T1059.001"]},
}

LOGON_TYPES = {
    "2": "interactive",
    "3": "network",
    "4": "batch",
    "5": "service",
    "7": "unlock",
    "8": "network_cleartext",
    "9": "new_credentials",
    "10": "remote_interactive",
    "11": "cached_interactive",
}

PRIVILEGED_GROUPS = {"administrators", "domain admins", "enterprise admins", "schema admins"}
PRIVILEGED_SID_RE = re.compile(r"^S-1-5-32-544$|^S-1-5-21-.+-(512|518|519)$", re.I)

SUSPICIOUS_POWERSHELL = [
    "-encodedcommand",
    "-enc ",
    "frombase64string",
    "invoke-expression",
    "iex(",
    "iex (",
    "downloadstring",
    "downloadfile",
    "invoke-webrequest",
    "net.webclient",
    "invoke-mimikatz",
    "-windowstyle hidden",
    "bypass",
]


# --------------------------------------------------------------------------
# Format detection
# --------------------------------------------------------------------------
def is_windows_log(filename: str, content: bytes) -> bool:
    """Guess whether an uploaded file or pasted text holds Windows events."""
    name = (filename or "").lower()
    if content[:8] == EVTX_MAGIC or name.endswith(".evtx"):
        return True
    head = content[:4096].decode("utf-8-sig", errors="ignore").lstrip()
    if "schemas.microsoft.com/win/2004/08/events/event" in head:
        return True
    if head.startswith(("{", "[")) and re.search(r'"(ProviderName|LogName|EventID|Id)"\s*:', head):
        return bool(re.search(r'"(ProviderName|LogName|Channel)"', head))
    first = head.splitlines()[0] if head else ""
    return first.lower().replace('"', "").startswith("level,date and time,source,event id")


# --------------------------------------------------------------------------
# Readers: each yields normalised event dicts
# --------------------------------------------------------------------------
def _to_int(value: Any) -> Optional[int]:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def _parse_time(value: Any) -> Optional[datetime]:
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    text = str(value).strip()
    m = re.match(r"^/Date\((-?\d+)\)/$", text)  # PowerShell 5.1 ConvertTo-Json
    if m:
        return datetime.fromtimestamp(int(m.group(1)) / 1000, tz=timezone.utc)
    text = text.replace("Z", "+00:00")
    m = re.match(r"^(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2})(\.\d+)?(.*)$", text)
    if m:  # Python's fromisoformat accepts at most 6 fractional digits
        frac = (m.group(2) or "")[:7]
        text = m.group(1) + frac + m.group(3)
    try:
        ts = datetime.fromisoformat(text)
        return ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)
    except ValueError:
        pass
    for fmt in ("%m/%d/%Y %I:%M:%S %p", "%d/%m/%Y %H:%M:%S", "%m/%d/%Y %H:%M:%S"):
        try:
            return datetime.strptime(text, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def _event_from_xml(elem: ET.Element) -> Dict[str, Any]:
    def find(path: str) -> Optional[ET.Element]:
        return elem.find(path.replace("e:", EVENT_NS))

    system = find("e:System")
    out: Dict[str, Any] = {"data": {}}
    if system is not None:
        prov = system.find(f"{EVENT_NS}Provider")
        out["provider"] = prov.get("Name") if prov is not None else None
        out["event_id"] = _to_int(system.findtext(f"{EVENT_NS}EventID"))
        out["level"] = _to_int(system.findtext(f"{EVENT_NS}Level"))
        kw = system.findtext(f"{EVENT_NS}Keywords")
        out["keywords"] = int(kw, 16) if kw and kw.startswith("0x") else None
        tc = system.find(f"{EVENT_NS}TimeCreated")
        out["time"] = tc.get("SystemTime") if tc is not None else None
        out["record_id"] = _to_int(system.findtext(f"{EVENT_NS}EventRecordID"))
        out["channel"] = system.findtext(f"{EVENT_NS}Channel")
        out["computer"] = system.findtext(f"{EVENT_NS}Computer")
        ex = system.find(f"{EVENT_NS}Execution")
        out["pid"] = ex.get("ProcessID") if ex is not None else None
        sec = system.find(f"{EVENT_NS}Security")
        out["user_sid"] = sec.get("UserID") if sec is not None else None
    for section in ("EventData", "UserData"):
        node = find(f"e:{section}")
        if node is None:
            continue
        datas = list(node.iter(f"{EVENT_NS}Data")) or list(node.iter())
        for i, d in enumerate(datas):
            if d is node:
                continue
            key = d.get("Name") or d.tag.split("}")[-1]
            if key == "Data":
                key = f"param{i}"
            if d.text and d.text.strip():
                out["data"][key] = d.text.strip()
    rendering = find("e:RenderingInfo")
    if rendering is not None:
        out["message"] = rendering.findtext(f"{EVENT_NS}Message")
    return out


def read_xml(text: str) -> Iterable[Dict[str, Any]]:
    """Read one or many <Event> elements (with or without a root element)."""
    text = re.sub(r"<\?xml[^>]*\?>", "", text.lstrip("\ufeff"))
    try:
        root = ET.fromstring(f"<Events>{text}</Events>")
    except ET.ParseError:
        root = ET.fromstring(text)
    for elem in root.iter(f"{EVENT_NS}Event"):
        yield _event_from_xml(elem)


def read_evtx(content: bytes) -> Iterable[Dict[str, Any]]:
    """Read a binary .evtx file. Needs ``pip install python-evtx``."""
    try:
        from Evtx.Evtx import FileHeader  # type: ignore
    except ImportError as exc:  # pragma: no cover - depends on optional package
        raise RuntimeError(
            "Reading .evtx files needs the optional package python-evtx "
            "(pip install python-evtx). XML, JSON and CSV exports work without it."
        ) from exc
    header = FileHeader(content, 0x0)
    for chunk in header.chunks():
        for record in chunk.records():
            try:
                yield from read_xml(record.xml())
            except Exception:  # a damaged record should not stop the file
                continue


def read_json(text: str) -> Iterable[Dict[str, Any]]:
    """Read JSON (an object or array) or JSON Lines."""
    text = text.lstrip("\ufeff").strip()
    items: List[Any]
    try:
        loaded = json.loads(text)
        items = loaded if isinstance(loaded, list) else [loaded]
    except json.JSONDecodeError:
        items = [json.loads(line) for line in text.splitlines() if line.strip()]
    for item in items:
        if not isinstance(item, dict):
            continue
        g = lambda *keys: next((item[k] for k in keys if item.get(k) not in (None, "")), None)  # noqa: E731
        data = g("EventData", "event_data", "data") or {}
        if isinstance(data, list):  # Properties as a list of {Value: ...}
            data = {f"param{i}": (d.get("Value") if isinstance(d, dict) else d) for i, d in enumerate(data)}
        level = g("Level")
        yield {
            "provider": g("ProviderName", "Provider", "provider", "Source"),
            "event_id": _to_int(g("Id", "EventID", "EventId", "event_id")),
            "level": _to_int(level) if _to_int(level) is not None else None,
            "level_name": g("LevelDisplayName", "level_name"),
            "keywords": None,
            "keywords_names": g("KeywordsDisplayNames"),
            "time": g("TimeCreated", "TimeGenerated", "time", "@timestamp"),
            "record_id": _to_int(g("RecordId", "RecordNumber", "record_id")),
            "channel": g("LogName", "Channel", "channel"),
            "computer": g("MachineName", "Computer", "computer"),
            "pid": g("ProcessId", "pid"),
            "user_sid": g("UserId", "user_sid"),
            "message": g("Message", "message"),
            "data": {str(k): v for k, v in dict(data).items() if v not in (None, "")},
        }


def read_csv(text: str) -> Iterable[Dict[str, Any]]:
    """Read a CSV file saved from Event Viewer."""
    rows = list(csv.reader(io.StringIO(text.lstrip("\ufeff"))))
    if not rows:
        return
    header = [h.strip().lower() for h in rows[0]]

    def col(row: List[str], name: str) -> Optional[str]:
        return row[header.index(name)] if name in header and header.index(name) < len(row) else None

    for row in rows[1:]:
        if not row:
            continue
        message = row[len(header)] if len(row) > len(header) else col(row, "message")
        yield {
            "provider": col(row, "source"),
            "event_id": _to_int(col(row, "event id")),
            "level": None,
            "level_name": col(row, "level"),
            "keywords": None,
            "time": col(row, "date and time"),
            "record_id": None,
            "channel": None,
            "computer": None,
            "pid": None,
            "user_sid": None,
            "message": message,
            "task": col(row, "task category"),
            "data": {},
        }


def read_windows_events(content: bytes, filename: str = "") -> List[Dict[str, Any]]:
    """Pick the reader from the file's magic bytes, extension or content."""
    name = (filename or "").lower()
    if content[:8] == EVTX_MAGIC or name.endswith(".evtx"):
        raw = list(read_evtx(content))
    else:
        text = content.decode("utf-8-sig", errors="replace")
        stripped = text.lstrip()
        if stripped.startswith("<") or name.endswith(".xml"):
            raw = list(read_xml(text))
        elif stripped.startswith(("{", "[")) or name.endswith((".json", ".jsonl")):
            raw = list(read_json(text))
        else:
            raw = list(read_csv(text))
    return [normalise(e) for e in raw]


# --------------------------------------------------------------------------
# Normalisation
# --------------------------------------------------------------------------
def _severity(event: Dict[str, Any]) -> str:
    kw = event.get("keywords")
    names = str(event.get("keywords_names") or "").lower()
    if (kw is not None and kw & AUDIT_FAILURE_KEYWORD) or "audit failure" in names:
        return "WARN"
    if event.get("level") is not None and event["level"] in LEVEL_TO_SEVERITY:
        if event["level"] == 0 and event.get("event_id") == 4625:
            return "WARN"
        return LEVEL_TO_SEVERITY[event["level"]]
    name = str(event.get("level_name") or "").lower()
    return LEVEL_NAME_TO_SEVERITY.get(name, "WARN" if event.get("event_id") == 4625 else "INFO")


def _describe(event: Dict[str, Any], user: Optional[str], ip: Optional[str]) -> str:
    eid = event.get("event_id")
    info = SECURITY_EVENTS.get(eid or -1)
    parts = [f"{eid} {info['name']}" if info else f"Event {eid}"]
    d = event.get("data", {})
    if user:
        parts.append(f"user={user}")
    if ip:
        parts.append(f"src={ip}")
    lt = d.get("LogonType")
    if lt:
        parts.append(f"logon_type={LOGON_TYPES.get(str(lt), lt)}")
    for key in ("ServiceName", "TaskName", "NewProcessName", "TargetSid", "Status"):
        if d.get(key):
            parts.append(f"{key}={d[key]}")
    return " ".join(parts)


def normalise(event: Dict[str, Any]) -> Dict[str, Any]:
    """Map a raw event to the record shape os_parser uses, plus Windows fields."""
    d = event.get("data", {}) or {}
    ts = _parse_time(event.get("time"))
    user = d.get("TargetUserName") or d.get("SubjectUserName") or d.get("AccountName")
    ip = d.get("IpAddress") or d.get("SourceAddress") or d.get("ClientAddress")
    if ip in ("-", "::1", "127.0.0.1", ""):
        ip = None if ip in ("-", "") else ip
    eid = event.get("event_id")
    info = SECURITY_EVENTS.get(eid or -1, {})
    message = (event.get("message") or "").strip() or _describe(event, user, ip)
    return {
        "timestamp": ts,
        "timestamp_raw": ts.isoformat() if ts else (str(event.get("time")) if event.get("time") else None),
        "severity": _severity(event),
        "service": event.get("provider"),
        "pid": event.get("pid"),
        "message": message.splitlines()[0][:500] if message else "",
        "full_message": message,
        "log_type": "windows",
        "channel": event.get("channel"),
        "event_id": eid,
        "record_id": event.get("record_id"),
        "computer": event.get("computer"),
        "user": user,
        "user_sid": event.get("user_sid") or d.get("TargetUserSid") or d.get("SubjectUserSid"),
        "source_ip": ip,
        "logon_type": LOGON_TYPES.get(str(d.get("LogonType")), d.get("LogonType")) if d.get("LogonType") else None,
        "category": info.get("category"),
        "attack": list(info.get("attack", [])),
        "data": d,
    }


# --------------------------------------------------------------------------
# Detections
# --------------------------------------------------------------------------
def _finding(kind: str, severity: str, events: List[Dict[str, Any]], message: str, attack: List[str]) -> Dict[str, Any]:
    first = events[0] if events else {}
    return {
        "type": kind,
        "severity": severity,
        "timestamp_raw": first.get("timestamp_raw"),
        "service": f"detection:{kind}",
        "message": message,
        "details": message,
        "attack": attack,
        "count": len(events),
        "event_ids": sorted({e.get("event_id") for e in events if e.get("event_id") is not None}),
        "record_ids": [e.get("record_id") for e in events[:50] if e.get("record_id") is not None],
        "computer": first.get("computer"),
    }


def detect(
    events: List[Dict[str, Any]],
    failed_logon_threshold: int = 5,
    window_minutes: int = 10,
) -> List[Dict[str, Any]]:
    """Rule-based detections over normalised events. Thresholds are tunable."""
    findings: List[Dict[str, Any]] = []
    window = timedelta(minutes=window_minutes)
    by_id: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for e in events:
        if e.get("event_id") is not None:
            by_id[e["event_id"]].append(e)

    # Brute force: many failed logons from one source (or against one account) in a window.
    failures: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for e in by_id.get(4625, []):
        failures[e.get("source_ip") or f"user:{e.get('user')}"].append(e)
    flagged_sources = set()
    for key, evs in failures.items():
        evs = sorted([e for e in evs if e.get("timestamp")], key=lambda x: x["timestamp"]) or evs
        start = 0
        for end in range(len(evs)):
            if evs[end].get("timestamp") and evs[start].get("timestamp"):
                while evs[end]["timestamp"] - evs[start]["timestamp"] > window:
                    start += 1
            if end - start + 1 >= failed_logon_threshold:
                users = sorted({str(e.get("user")) for e in evs[start:end + 1]})
                findings.append(_finding(
                    "brute_force", "HIGH", evs[start:end + 1],
                    f"{end - start + 1} failed logons from {key} within {window_minutes} min (accounts: {', '.join(users[:5])})",
                    ["T1110"],
                ))
                flagged_sources.add(key)
                break

    # Success after failures from the same source.
    for e in by_id.get(4624, []):
        key = e.get("source_ip") or f"user:{e.get('user')}"
        if key not in flagged_sources or not e.get("timestamp"):
            continue
        prior = [f for f in failures.get(key, []) if f.get("timestamp") and timedelta(0) <= e["timestamp"] - f["timestamp"] <= window]
        if len(prior) >= failed_logon_threshold:
            findings.append(_finding(
                "success_after_failures", "CRITICAL", prior + [e],
                f"Successful logon for {e.get('user')} from {key} after {len(prior)} failures",
                ["T1110", "T1078"],
            ))

    simple_rules = [
        (1102, "log_cleared", "CRITICAL", "Security audit log was cleared"),
        (4719, "audit_policy_changed", "HIGH", "System audit policy was changed"),
        (7045, "service_installed", "MEDIUM", "A new service was installed"),
        (4697, "service_installed", "MEDIUM", "A new service was installed"),
        (4698, "scheduled_task_created", "MEDIUM", "A scheduled task was created"),
        (4720, "account_created", "MEDIUM", "A user account was created"),
        (4740, "account_lockout", "LOW", "A user account was locked out"),
    ]
    for eid, kind, sev, text in simple_rules:
        for e in by_id.get(eid, []):
            extra = _describe(e, e.get("user"), e.get("source_ip")).split(" ", 1)[-1]
            findings.append(_finding(kind, sev, [e], f"{text}: {extra}", SECURITY_EVENTS[eid]["attack"]))
    for e in by_id.get(104, []):
        if "eventlog" in str(e.get("service") or "").lower():
            findings.append(_finding("log_cleared", "CRITICAL", [e], "An event log was cleared", ["T1070.001"]))

    for eid in (4728, 4732, 4756):
        for e in by_id.get(eid, []):
            d = e.get("data", {})
            group = str(d.get("TargetUserName") or "").lower()
            sid = str(d.get("TargetSid") or "")
            if group in PRIVILEGED_GROUPS or PRIVILEGED_SID_RE.match(sid):
                member = d.get("MemberName") or d.get("MemberSid") or "unknown member"
                findings.append(_finding(
                    "privileged_group_add", "HIGH", [e],
                    f"{member} added to privileged group {d.get('TargetUserName') or sid}",
                    ["T1098"],
                ))

    for e in by_id.get(4104, []) + by_id.get(4688, []):
        d = e.get("data", {})
        text = " ".join(str(d.get(k, "")) for k in ("ScriptBlockText", "CommandLine", "NewProcessName")).lower()
        hits = [s.strip() for s in SUSPICIOUS_POWERSHELL if s in text]
        if hits and ("powershell" in text or e.get("event_id") == 4104):
            findings.append(_finding(
                "suspicious_powershell", "HIGH", [e],
                f"PowerShell with suspicious indicators: {', '.join(sorted(set(hits)))}",
                ["T1059.001"],
            ))
    return findings


# --------------------------------------------------------------------------
# Report (same keys as os_parser.parse_os_logs, plus Windows extras)
# --------------------------------------------------------------------------
def build_report(events: List[Dict[str, Any]], **detect_kwargs: Any) -> Dict[str, Any]:
    severity_counts = Counter(e.get("severity", "INFO") for e in events)
    providers = Counter(e.get("service") or "unknown" for e in events)
    errors_over_time: Dict[datetime, int] = defaultdict(int)
    for e in events:
        if e.get("severity") in ("ERROR", "CRIT") and e.get("timestamp"):
            errors_over_time[e["timestamp"].replace(minute=0, second=0, microsecond=0)] += 1

    security_events = [e for e in events if e.get("event_id") in SECURITY_EVENTS]
    system_events = [e for e in events if (e.get("channel") or "").lower() == "system" and e.get("severity") in ("ERROR", "CRIT")]
    findings = detect(events, **detect_kwargs)

    logons = Counter()
    for e in events:
        if e.get("event_id") == 4624:
            logons[f"success:{e.get('logon_type') or 'unknown'}"] += 1
        elif e.get("event_id") == 4625:
            logons["failed"] += 1

    times = [e["timestamp"] for e in events if e.get("timestamp")]
    return {
        "summary": {
            "total_lines": len(events),
            "log_type": "windows",
            "unique_services": len(providers),
            "channels": dict(Counter(e.get("channel") or "unknown" for e in events)),
            "computers": sorted({e["computer"] for e in events if e.get("computer")}),
            "first_event": min(times).isoformat() if times else None,
            "last_event": max(times).isoformat() if times else None,
            "detections": len(findings),
        },
        "severity_counts": severity_counts,
        "errors_over_time": errors_over_time,
        "top_services": providers.most_common(10),
        "event_id_counts": Counter(e.get("event_id") for e in events).most_common(20),
        "logon_summary": dict(logons),
        "security_events": security_events[:50],
        "kernel_events": system_events[:50],
        "anomalies": findings,
        "detections": findings,
        "raw": events[:500],
        "lines": events,
    }


def parse_windows_logs_from_bytes(blobs: List[Dict[str, Any]], **detect_kwargs: Any) -> Dict[str, Any]:
    """blobs: list of {content: bytes, filename: str}, as in os_parser."""
    events: List[Dict[str, Any]] = []
    for blob in blobs:
        events.extend(read_windows_events(blob["content"], blob.get("filename", "")))
    events.sort(key=lambda e: (e.get("timestamp") is None, e.get("timestamp") or datetime.min.replace(tzinfo=timezone.utc)))
    return build_report(events, **detect_kwargs)


def parse_windows_logs_text(text: str, **detect_kwargs: Any) -> Dict[str, Any]:
    return parse_windows_logs_from_bytes([{"content": (text or "").encode("utf-8"), "filename": ""}], **detect_kwargs)


# --------------------------------------------------------------------------
# SIEM export
# --------------------------------------------------------------------------
def to_siem_records(report: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Flatten events and detections to ECS-style records (one dict per line)."""
    out: List[Dict[str, Any]] = []
    for e in report.get("lines", []):
        rec = {
            "@timestamp": e.get("timestamp_raw"),
            "event.kind": "event",
            "event.code": e.get("event_id"),
            "event.provider": e.get("service"),
            "event.category": e.get("category"),
            "event.severity_label": e.get("severity"),
            "winlog.channel": e.get("channel"),
            "winlog.record_id": e.get("record_id"),
            "winlog.event_data": e.get("data") or None,
            "host.name": e.get("computer"),
            "user.name": e.get("user"),
            "user.id": e.get("user_sid"),
            "source.ip": e.get("source_ip"),
            "winlog.logon.type": e.get("logon_type"),
            "threat.technique.id": e.get("attack") or None,
            "message": e.get("message"),
        }
        out.append({k: v for k, v in rec.items() if v not in (None, "", [])})
    for f in report.get("detections", []):
        rec = {
            "@timestamp": f.get("timestamp_raw"),
            "event.kind": "alert",
            "rule.name": f.get("type"),
            "event.severity_label": f.get("severity"),
            "host.name": f.get("computer"),
            "threat.technique.id": f.get("attack") or None,
            "related.event_codes": f.get("event_ids"),
            "related.record_ids": f.get("record_ids"),
            "event.count": f.get("count"),
            "message": f.get("message"),
        }
        out.append({k: v for k, v in rec.items() if v not in (None, "", [])})
    return out


def write_jsonl(records: Iterable[Dict[str, Any]], path: str) -> int:
    n = 0
    with open(path, "w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, default=str) + "\n")
            n += 1
    return n


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Parse Windows event logs and run security detections.")
    ap.add_argument("files", nargs="+", help=".evtx, .xml, .json/.jsonl or Event Viewer .csv files")
    ap.add_argument("--jsonl", help="write ECS-style events and alerts to this JSON Lines file")
    ap.add_argument("--failed-logons", type=int, default=5, help="brute-force threshold (default 5)")
    ap.add_argument("--window", type=int, default=10, help="brute-force window in minutes (default 10)")
    args = ap.parse_args(argv)

    blobs = []
    for path in args.files:
        with open(path, "rb") as fh:
            blobs.append({"content": fh.read(), "filename": path})
    report = parse_windows_logs_from_bytes(blobs, failed_logon_threshold=args.failed_logons, window_minutes=args.window)
    s = report["summary"]
    print(f"events: {s['total_lines']}  channels: {s['channels']}  first: {s['first_event']}  last: {s['last_event']}")
    print(f"severity: {dict(report['severity_counts'])}")
    print(f"top event IDs: {report['event_id_counts'][:10]}")
    print(f"logons: {report['logon_summary']}")
    print(f"detections: {len(report['detections'])}")
    for f in report["detections"][:20]:
        print(f"  [{f['severity']}] {f['type']}: {f['message']}")
    if args.jsonl:
        n = write_jsonl(to_siem_records(report), args.jsonl)
        print(f"wrote {n} records to {args.jsonl}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

import io

from logai.parsers.os_parser import parse_os_logs


def test_parse_syslog():
    lines = [
        "Jan 12 10:22:11 host1 sshd[1234]: Failed password for root from 1.2.3.4 port 22 ssh2",
        "Jan 12 10:23:11 host1 sudo:    user : TTY=pts/0 ; PWD=/home ; USER=root ; COMMAND=/bin/ls",
    ]
    report = parse_os_logs(lines)
    assert report["summary"]["total_lines"] == 2
    assert report["severity_counts"]
    assert report["security_events"]


def test_parse_dmesg():
    lines = ["[    1.234567] kernel: OOM killer invoked", "[    2.000000] systemd: Starting udev"]
    report = parse_os_logs(lines)
    assert report["summary"]["total_lines"] == 2
    assert report["kernel_events"]


def test_parse_generic():
    lines = ["2025-01-01T12:00:00Z app: info starting up", "2025-01-01T12:01:00Z app: error failed"]
    report = parse_os_logs(lines)
    assert report["summary"]["total_lines"] == 2
    assert report["severity_counts"].get("ERROR") == 1


def test_large_streaming():
    lines = [f"Jan 12 10:22:{i:02d} host proc[{i}]: info message {i}" for i in range(100)]
    report = parse_os_logs(lines)
    assert report["summary"]["total_lines"] == 100


def test_parse_generic_timestamp_variants():
    lines = [
        "2025-01-01 12:00:00,123 worker: warning queue slow",
        "2025-01-01T12:00:00.5+04:00 api: error timeout",
        "2025-01-01T12:00:00 db: info ready",
    ]
    report = parse_os_logs(lines)
    assert report["severity_counts"] == {"WARN": 1, "ERROR": 1, "INFO": 1}

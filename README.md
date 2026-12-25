<!--
Built on LogAI. Copyright (c) 2023 Salesforce.com, inc. SPDX-License-Identifier: BSD-3-Clause.
Extensions copyright (c) 2025-2026 Syed Haider Ali, Aitropolis Technologies Ltd, under the same licence.
-->

![LogsAnalytics](docs/assets/banner.svg)

<p align="center">
  <a href="LICENSE.txt"><img alt="Licence: BSD-3-Clause" src="https://img.shields.io/badge/licence-BSD--3--Clause-blue.svg"></a>
  <img alt="Python 3.10 to 3.13" src="https://img.shields.io/badge/python-3.10%20%E2%80%93%203.13-3776AB.svg">
  <img alt="Dash GUI" src="https://img.shields.io/badge/GUI-Plotly%20Dash-119DFF.svg">
  <img alt="Windows events" src="https://img.shields.io/badge/Windows-evtx%20%7C%20XML%20%7C%20JSONL%20%7C%20CSV-0078D6.svg">
  <img alt="Built on LogAI" src="https://img.shields.io/badge/built%20on-Salesforce%20LogAI-00A1E0.svg">
</p>

# LogsAnalytics

**One workspace for log intelligence:** parse, summarise, cluster and find anomalies in application logs; read Linux, macOS and Windows system logs with security detections; decode vehicle telemetry (Teltonika and Ruptela AVL); and pull logs straight from MySQL, PostgreSQL, MongoDB or Cassandra.

It extends [Salesforce LogAI](https://github.com/salesforce/logai), the open-source log analytics library, with a redesigned GUI, OS and Windows security analytics, telemetry decoding, a database gateway and encrypted credential storage. The Windows module is the starting point for the log pipeline of a SIEM.

---

## Contents

- [What it does](#what-it-does)
- [Windows event logs](#windows-event-logs)
- [Linux and macOS logs](#linux-and-macos-logs)
- [Vehicle telemetry (AVL)](#vehicle-telemetry-avl)
- [Databases as log sources](#databases-as-log-sources)
- [Architecture](#architecture)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Use it from Python or the command line](#use-it-from-python-or-the-command-line)
- [Tests](#tests)
- [Project layout](#project-layout)
- [Privacy and safe use](#privacy-and-safe-use)
- [Limitations and roadmap](#limitations-and-roadmap)
- [Credits and licence](#credits-and-licence)

---

## What it does

| Area | Capability |
|---|---|
| **Log intelligence** (LogAI core) | Auto-parsing (Drain, AEL, IPLoM); vectorisation (TF-IDF, Word2Vec, FastText, semantic, sequential, LogBERT); clustering (K-Means, DBSCAN, BIRCH); anomaly detection (Isolation Forest, One-class SVM, Local Outlier Factor, ETS, distribution divergence, DBL, LSTM / CNN / Transformer forecasting, LogBERT) |
| **Unified Analysis Workspace** (GUI) | One page with tabs for Overview / Summarisation, Clustering, Anomalies, Telemetry Parser and OS Logs; custom CSV and custom log types with attribute selection |
| **Windows event logs** (new) | Reads `.evtx`, event XML, JSON Lines and Event Viewer CSV; normalises events; 10 rule-based security detections mapped to MITRE ATT&CK; ECS-style export for a SIEM; PowerShell collector |
| **Linux and macOS logs** | syslog, auth, dmesg, journal-style and `.gz` files: severity, errors over time, top services, SSH / sudo security events, kernel events, simple anomaly heuristics; live tail of `/var/log/syslog` |
| **Remote audit collection** | Runs the audit script on a remote Linux or macOS host over SSH and analyses the result: logins and source IPs, failed SSH logins, sudo commands, recent shell history, package changes, files changed in `/etc` and `/var/www`, top processes |
| **Vehicle telemetry** | Decodes Teltonika Codec 8 / 8E and Ruptela AVL records from hex; extracts JSON payloads from telemetry logs, detects the protocol, validates and summarises; AVL strategy page; RabbitMQ consumer reference |
| **Databases as log sources** | FastAPI gateway for MySQL, PostgreSQL, MongoDB and Cassandra: connection profiles, tables and schema, column mapping, log extraction |
| **Credentials** | Database passwords stored encrypted (Fernet); masked in the GUI |
| **Built-in documentation** | How it works, features, data types, architecture, API docs and environment setup pages inside the app |

## Windows event logs

`logai/logai/parsers/windows_parser.py` reads Windows events and produces the same report as the Linux parser, so the **OS Logs** tab shows Windows files with no extra steps. It adds Windows-specific security analytics on top.

**Inputs**

| Format | Where it comes from | Needs |
|---|---|---|
| `.evtx` | Event Viewer "Save All Events As", `wevtutil epl` | `pip install python-evtx` |
| Event XML | `wevtutil qe Security /f:xml`, `Get-WinEvent` + `ToXml()` | standard library |
| JSON / JSON Lines | `scripts/osscripts/collect_windows_events.ps1`, `Get-WinEvent \| ConvertTo-Json` | standard library |
| CSV | Event Viewer "Save All Events As" > CSV | standard library |

Each event is normalised to time (UTC), severity, channel, provider, event ID, record ID, computer, user and SID, source IP, logon type and the named `EventData` fields.

**Security detections**

| Detection | Event IDs | Severity | MITRE ATT&CK |
|---|---|---|---|
| Brute force: 5+ failed logons from one source within 10 minutes (tunable) | 4625 | High | T1110 |
| Successful logon after a brute-force run from the same source | 4625 → 4624 | Critical | T1110, T1078 |
| Audit or event log cleared | 1102, 104 | Critical | T1070.001 |
| System audit policy changed | 4719 | High | T1562.002 |
| Member added to a privileged group (Administrators, Domain / Enterprise / Schema Admins) | 4728, 4732, 4756 | High | T1098 |
| Suspicious PowerShell (encoded commands, `IEX`, `DownloadString`, `FromBase64String`, hidden window, bypass) | 4104, 4688 | High | T1059.001 |
| New service installed | 7045, 4697 | Medium | T1543.003 |
| Scheduled task created | 4698 | Medium | T1053.005 |
| User account created | 4720 | Medium | T1136.001 |
| Account locked out | 4740 | Low | — |

The report also gives logon counts by logon type, the top event IDs, channels and computers seen, and the time range covered.

**SIEM export.** `to_siem_records()` writes events and alerts as flat records with Elastic Common Schema (ECS) style field names (`@timestamp`, `event.code`, `event.kind`, `host.name`, `user.name`, `source.ip`, `winlog.channel`, `winlog.event_data`, `rule.name`, `threat.technique.id`). Write them as JSON Lines and forward them to any SIEM that ingests JSON.

**Collecting events.** On the Windows machine:

```powershell
# Last 24 hours of Security, System, Application, PowerShell, Sysmon and Defender logs
# (run as administrator to include the Security log)
.\scripts\osscripts\collect_windows_events.ps1 -Hours 24

# Faster: skip the rendered message text
.\scripts\osscripts\collect_windows_events.ps1 -Hours 6 -Logs Security,System -NoMessage -OutDir C:\Temp

# Remote machine over WinRM
Invoke-Command -ComputerName SRV01 -FilePath .\scripts\osscripts\collect_windows_events.ps1 -ArgumentList 24
```

The collector is read-only. It writes `<COMPUTER>_<timestamp>_windows_events.jsonl`, which you upload in the OS Logs tab or pass to the command line tool.

## Linux and macOS logs

`logai/logai/parsers/os_parser.py` detects the log type per line (syslog, auth, dmesg, journal, generic with ISO timestamps) and reports severity counts, errors per hour, top services, SSH and sudo events, kernel events, and anomalies such as error spikes. Upload files (including `.gz`), paste text, or turn on live tail of `/var/log/syslog`.

`scripts/osscripts/oslogsubuntu.sh` collects a 24-hour security and audit report from a host. Run it locally, or from the GUI against a remote host over SSH (`scripts/remotemonitor.sh` does the same from a shell).

## Vehicle telemetry (AVL)

The **Telemetry** page and the Telemetry Parser tab decode GPS tracker data:

- **Teltonika** Codec 8 and Codec 8 Extended, and **Ruptela** records, from hex (`logai/gui/utils/avl_parser.py`): timestamp, priority, GPS (longitude, latitude, altitude, angle, satellites, speed) and IO elements with the event ID;
- telemetry log files with embedded JSON: extracts the JSON block, validates the hex payload, detects the protocol from the tracker type or the payload, decodes it and summarises the whole file;
- JavaScript reference parsers and a RabbitMQ consumer in `docs/` for a streaming pipeline.

## Databases as log sources

`db_gateway/` is a small FastAPI service (port 9000) with clients for **MySQL, PostgreSQL, MongoDB and Cassandra**.

| Endpoint | Purpose |
|---|---|
| `POST /profiles/test` | Test a connection |
| `POST /profiles`, `GET /profiles`, `GET /profiles/{id}` | Save and list connection profiles |
| `GET /profiles/{id}/tables`, `GET /profiles/{id}/schema` | Browse tables and columns |
| `POST /profiles/{id}/mapping`, `GET /profiles/{id}/mapping` | Map columns to timestamp, level, message and attributes |
| `POST /profiles/{id}/logs` | Pull log rows into the analysis workspace |

The GUI's **DB Source** and **DB Connections** pages use it. Credentials are encrypted at rest.

## Architecture

```mermaid
flowchart LR
    subgraph Sources
        A[Log files<br/>HDFS, BGL, CSV, custom]
        B[Linux / macOS<br/>syslog, auth, dmesg]
        C[Windows<br/>evtx, XML, JSONL, CSV]
        D[AVL trackers<br/>Teltonika, Ruptela]
        E[(MySQL, PostgreSQL,<br/>MongoDB, Cassandra)]
    end
    E --> G[DB gateway<br/>FastAPI :9000]
    A --> L[LogAI pipeline<br/>parse, vectorise,<br/>cluster, detect]
    G --> L
    B --> O[OS parser]
    C --> W[Windows parser<br/>+ detections]
    D --> T[AVL decoder]
    L --> UI[Dash GUI :8050<br/>Unified Analysis Workspace]
    O --> UI
    W --> UI
    T --> UI
    W --> S[ECS JSON Lines<br/>for a SIEM]
```

More detail: [docs/03-SYSTEM-ARCHITECTURE.md](docs/03-SYSTEM-ARCHITECTURE.md), [docs/06-DATA-FLOWS.md](docs/06-DATA-FLOWS.md), [docs/07-MICROSERVICES.md](docs/07-MICROSERVICES.md).

## Quick start

Requires Python 3.10 to 3.13 (3.11 recommended).

```bash
git clone https://github.com/HaliSyed/LogsAnalytics-App_OS.git
cd LogsAnalytics-App_OS

python3.11 -m venv .venv311
source .venv311/bin/activate          # Windows: .venv311\Scripts\activate
pip install -U pip
pip install -r requirements.txt       # includes the GUI, DB clients and python-evtx
python -m nltk.downloader punkt punkt_tab

# Start the GUI on http://127.0.0.1:8050
python start_gui.py

# Optional: start the DB gateway on port 9000 (another terminal)
python -m db_gateway.app
```

On Linux and macOS, `./start_gui.sh` starts both services and `./stop_services.sh` stops them. Step-by-step guides are in [docs/guides/](docs/guides/).

## Configuration

| Variable | Default | Used for |
|---|---|---|
| `DASH_HOST`, `DASH_PORT` | `127.0.0.1`, `8050` | GUI address |
| `DB_GATEWAY_URL` | `http://localhost:9000` | Where the GUI finds the gateway |
| `DB_GATEWAY_HOST`, `DB_GATEWAY_PORT` | `0.0.0.0`, `9000` | Gateway bind address (set `127.0.0.1` outside a private network) |
| `LOGAI_DATA_DIR` | `~/logai-data/testlogs` | Folder of logs the GUI lists |
| `LOGAI_SCRIPT_DIR` | `scripts/osscripts` | Audit scripts the GUI can run |
| `LOGAI_BROWSE_DIR` | `~/logai-data/testlogs` | Starting folder for file browsing |
| `LOGAI_LOG_SAVE_DIR` | `/tmp/logai_logs` | Where collected audit output is saved |
| `LOGAI_DEBUG_LOG` | `~/logai-data/errorlogs/logai_debug.log` | Telemetry parser debug log |
| `NLTK_DATA` | NLTK default | NLTK models location |

## Use it from Python or the command line

```python
from logai.parsers.windows_parser import parse_windows_logs_from_bytes, to_siem_records, write_jsonl

with open("Security.evtx", "rb") as fh:
    report = parse_windows_logs_from_bytes([{"content": fh.read(), "filename": "Security.evtx"}],
                                           failed_logon_threshold=5, window_minutes=10)

print(report["summary"])
for alert in report["detections"]:
    print(alert["severity"], alert["type"], alert["message"], alert["attack"])

write_jsonl(to_siem_records(report), "security_ecs.jsonl")
```

```bash
cd logai
python -m logai.parsers.windows_parser Security.evtx System.xml host_windows_events.jsonl --jsonl out.jsonl
```

The LogAI workflows (summarisation, clustering, anomaly detection from a JSON or YAML config) work as in upstream LogAI; see [logai/README.md](logai/README.md) and the notebooks in [logai/examples/](logai/examples/).

## Tests

```bash
cd logai
python -m pytest tests/logai/parsers        # OS and Windows parsers (no heavy dependencies)
python -m pytest tests                      # full suite
```

The Windows parser tests use only made-up events. They cover each input format, every detection rule, thresholds and time windows, and the SIEM export.

## Project layout

```
LogsAnalytics-App_OS/
├── start_gui.py, start_gui.sh, stop_services.sh   launchers
├── requirements.txt, setup.py                      dependencies
├── db_gateway/            FastAPI gateway and MySQL / PostgreSQL / MongoDB / Cassandra clients
├── docs/                  design docs (01 to 10), guides/, AVL and RabbitMQ reference code
├── scripts/
│   ├── osscripts/         oslogsubuntu.sh (Linux / macOS audit), collect_windows_events.ps1
│   └── remotemonitor.sh   run the audit on a remote host over SSH
└── logai/
    ├── gui/               Dash app: pages, callbacks, telemetry and AVL utilities
    ├── logai/             library: dataloader, preprocess, parsing, vectorisation,
    │                      algorithms, analysis, parsers/ (os_parser, windows_parser)
    ├── examples/          sample datasets (HDFS, BGL, HealthApp) and notebooks
    └── tests/
```

## Privacy and safe use

- Logs from real systems contain user names, IP addresses, host names and sometimes commands with secrets. Keep collected output out of the repository; `.gitignore` excludes `logai/logs/`, audit reports, `*.evtx` and `*_windows_events.jsonl`.
- The sample datasets are the public LogHub sets shipped with LogAI.
- The DB gateway has no authentication of its own. Keep it on a private network.
- Remote collection uses SSH credentials you enter in the GUI. The password is not stored, but it is passed to `sshpass` inside a shell command and host keys are not checked, so use it only on hosts and networks you trust, and prefer SSH keys.

## Limitations and roadmap

- Detections are rules with fixed thresholds, not a full correlation engine; tune `failed_logon_threshold` and `window_minutes` for your environment.
- `.evtx` reading with python-evtx is slow on large files (about 3.5 minutes for a 21 MB System log in testing). For large volumes, use the collector's JSON Lines output.
- Linux log parsing uses regular expressions and simple heuristics.
- Remote collection builds its `ssh` command as a shell string with `StrictHostKeyChecking=no`; moving it to an argument list with known-host checking is planned.
- Planned: Sysmon rules (process creation, network connections), Windows Defender events, live forwarding to a SIEM, correlation across Linux, Windows and telemetry sources, and learned anomaly detection on Windows event sequences.

## Credits and licence

Built on [LogAI](https://github.com/salesforce/logai) by Salesforce Research (Cheng et al., 2023, [arXiv:2301.13415](https://arxiv.org/abs/2301.13415)); please cite LogAI if you use the core library. Extensions by Syed Haider Ali ([Aitropolis Technologies Ltd](https://www.aitropolis.com)).

Released under the [BSD 3-Clause Licence](LICENSE.txt), the same as LogAI.

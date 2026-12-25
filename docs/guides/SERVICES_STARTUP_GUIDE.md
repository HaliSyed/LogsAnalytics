# LogAI Multi-Service Startup & Stop Scripts Documentation

## Overview

This document describes the startup and stop scripts for the LogAI full stack application, which includes:
- **GUI Application** (Dash web interface) running on port **8050**
- **DB Gateway** (FastAPI microservice) running on port **9000**

## Updated Scripts

### 1. `start_gui.sh` - Start Both Services

**Location**: `<repo>/start_gui.sh`

**Purpose**: Starts both the DB Gateway and GUI application services in background processes with proper logging and PID tracking.

**Usage**:
```bash
# Start both DB Gateway and GUI
./start_gui.sh

# Start only GUI (skip DB Gateway)
./start_gui.sh --no-gateway

# Start with debug output
./start_gui.sh --debug
```

**Key Features**:
- ✅ Validates environment (directories, virtual environment, Python version)
- ✅ Activates Python virtual environment (`.venv311`)
- ✅ Sets required environment variables
- ✅ Starts DB Gateway on port 9000
- ✅ Starts GUI on port 8050
- ✅ Saves PID file to `~/.logai/services.pid` for later stopping
- ✅ Creates separate log files for each service in `~/.logai/`
- ✅ Verifies services are running before completing startup
- ✅ Displays access URLs and instructions

**Service Startup Process**:

1. **Environment Validation** (STEP 1/5)
   - Checks root directory exists
   - Checks logai subdirectory exists
   - Checks virtual environment exists
   - Checks test logs directory (warning only)

2. **Virtual Environment Activation** (STEP 2/5)
   - Activates Python 3.11 virtual environment
   - Sets PATH and PYTHONHOME

3. **Python Version Check** (STEP 3/5)
   - Verifies Python 3.x is installed
   - Displays Python version

4. **Environment Variables** (STEP 4/5)
   - `PYTHONPATH=<repo>`
   - `LOGAI_DATA_DIR=~/logai-data/testlogs`
   - `DB_GATEWAY_URL=http://localhost:9000`

5. **Start Services** (STEP 5/5)
   - **DB Gateway**: Runs `python3 db_gateway/app.py`
     - FastAPI server with uvicorn on 0.0.0.0:9000
     - Log file: `~/.logai/db_gateway.log`
   - **GUI**: Runs `python3 -m gui.application`
     - Dash web application on 127.0.0.1:8050
     - Log file: `~/.logai/gui.log`

**Output Example**:
```
╔════════════════════════════════════════════════════════════╗
║       LogAI Full Stack (GUI + DB Gateway) Startup         ║
║              Version 2.0.0-multi-service                 ║
╚════════════════════════════════════════════════════════════╝

[INFO] Configuration:
  Root Directory: <repo>
  Virtual Env: <repo>/.venv311
  ...

[STEP 1/5] Validating environment...
✓ Environment validation passed

[STEP 2/5] Activating virtual environment...
✓ Virtual environment activated

[STEP 3/5] Python version: 3.11.14
✓ Python version OK

[STEP 4/5] Setting environment variables...
✓ Environment variables set

[STEP 5/5] Starting services...
✓ DB Gateway started (PID: 38905)
✓ GUI Application started (PID: 38913)

✓ LogAI Full Stack is now running!

  DB Gateway: http://localhost:9000
     Log: ~/.logai/db_gateway.log

  GUI Application: http://127.0.0.1:8050/
     Log: ~/.logai/gui.log

  PID File: ~/.logai/services.pid
```

### 2. `stop_services.sh` - Stop Both Services

**Location**: `<repo>/stop_services.sh`

**Purpose**: Gracefully stops both DB Gateway and GUI services, with optional force-kill capability.

**Usage**:
```bash
# Graceful stop (sends SIGTERM)
./stop_services.sh

# Force kill (sends SIGKILL)
./stop_services.sh --force
```

**Key Features**:
- ✅ Reads PIDs from `~/.logai/services.pid` file
- ✅ Stops services via PID file (preferred method)
- ✅ Falls back to port-based killing if PIDs are stale
- ✅ Supports both graceful (SIGTERM) and force (SIGKILL) stopping
- ✅ Kills processes on ports 9000 and 8050 as fallback
- ✅ Removes PID file after stopping
- ✅ Provides clear status messages

**Stop Process**:

1. **Read PID File** (~/.logai/services.pid)
   - Contains GATEWAY_PID and GUI_PID

2. **Stop DB Gateway**
   - Kill process by PID from file (graceful or force)
   - Fallback: Kill by port 9000

3. **Stop GUI**
   - Kill process by PID from file (graceful or force)
   - Fallback: Kill by port 8050

4. **Clean Up**
   - Remove PID file
   - Display completion status

**Output Example (Graceful)**:
```
╔════════════════════════════════════════════════════════════╗
║           LogAI Services Stop Script                      ║
║              Version 2.0.0-multi-service                 ║
╚════════════════════════════════════════════════════════════╝

[INFO] Configuration:
  Log Directory: ~/.logai
  PID File: ~/.logai/services.pid
  Stop Mode: GRACEFUL

→ Reading PIDs from ~/.logai/services.pid...
[DB Gateway] Stopping (PID: 38905)...
✓ DB Gateway gracefully stopped

[GUI] Stopping (PID: 38913)...
✓ GUI gracefully stopped

✓ PID file removed: ~/.logai/services.pid

✓ All LogAI services have been stopped

To restart the services, run:
  ./start_gui.sh
```

## Log Files

Log files are stored in `~/.logai/` directory:

### `~/.logai/db_gateway.log`
- Contains FastAPI/Uvicorn startup and request logs
- Useful for debugging database gateway issues
- Format: Structured text with timestamps

### `~/.logai/gui.log`
- Contains Dash application startup and request logs
- Useful for debugging web interface issues
- Format: Flask/Werkzeug logging format

### `~/.logai/services.pid`
- Text file containing process IDs of running services
- Format: `GATEWAY_PID=<pid>` and `GUI_PID=<pid>`
- Automatically removed when services are stopped

## Viewing Logs in Real-Time

```bash
# Watch DB Gateway logs as they update
tail -f ~/.logai/db_gateway.log

# Watch GUI logs as they update
tail -f ~/.logai/gui.log

# Watch last 50 lines of GUI logs
tail -50 ~/.logai/gui.log
```

## Environment Variables

Both scripts set and use the following environment variables:

| Variable | Default Value | Purpose |
|----------|---|---|
| `PYTHONPATH` | `<repo>` | Python module search path |
| `LOGAI_DATA_DIR` | `~/logai-data/testlogs` | Test logs directory |
| `DB_GATEWAY_URL` | `http://localhost:9000` | DB Gateway service URL |
| `DASH_HOST` | `127.0.0.1` | GUI host binding |
| `DASH_PORT` | `8050` | GUI port |
| `DB_GATEWAY_PORT` | `9000` | DB Gateway port |

## Accessing Services

After starting with `./start_gui.sh`:

| Service | URL | Purpose |
|---------|-----|---------|
| **GUI Application** | `http://127.0.0.1:8050/` | Web interface for log analysis |
| **DB Gateway API** | `http://localhost:9000/` | REST API for database connections |

## Service Dependencies

- **Python 3.11.14**
- **FastAPI** (DB Gateway)
- **Uvicorn** (ASGI server for DB Gateway)
- **Dash 2.18.2** (GUI framework)
- **Dash Bootstrap Components**
- **Flask** (underlying web framework)

## Troubleshooting

### Services won't start

1. **Check virtual environment**:
   ```bash
   ls -la <repo>/.venv311
   ```

2. **Check Python version**:
   ```bash
   <repo>/.venv311/bin/python3 --version
   ```

3. **Check logs**:
   ```bash
   cat ~/.logai/db_gateway.log
   cat ~/.logai/gui.log
   ```

### Port already in use

If port 8050 or 9000 is already in use:

```bash
# Kill existing process on port
lsof -ti:8050 | xargs kill -9  # GUI
lsof -ti:9000 | xargs kill -9  # DB Gateway

# Then start again
./start_gui.sh
```

### Permissions issues

If you get permission errors:

```bash
# Make scripts executable
chmod +x start_gui.sh stop_services.sh

# Create log directory if it doesn't exist
mkdir -p ~/.logai
```

## Implementation Details

### `start_gui.sh` Implementation

The script uses:
- **bash** shell scripting
- **nohup** to run processes in background
- **lsof** to check port availability
- **Color-coded output** for clarity
- **PID tracking** for clean shutdown

Key sections:
1. Configuration section (lines 1-60)
2. Environment validation (lines 67-95)
3. Virtual environment activation (lines 97-103)
4. Python version check (lines 105-113)
5. Environment variable setup (lines 115-128)
6. Service startup (lines 130-160)
7. Output and PID file creation (lines 162-190)

### `stop_services.sh` Implementation

The script uses:
- **PID file reading** for clean shutdown
- **kill signals** (SIGTERM for graceful, SIGKILL for force)
- **Port-based fallback** for stale PIDs
- **Error handling** for missing processes
- **Color-coded output** for status clarity

Key sections:
1. Configuration section (lines 1-38)
2. Command-line argument parsing (lines 40-50)
3. PID file reading (lines 60-82)
4. Port-based killing (lines 84-110)
5. Cleanup (lines 112-118)

## Migration from Old Startup Methods

Previously, the `start_gui.py` script was used to start the GUI only. The new `start_gui.sh` script:

✅ Starts **both** DB Gateway and GUI
✅ Uses **proper background processes** with nohup
✅ Provides **logging** for both services
✅ Creates **PID file** for clean shutdown
✅ Validates **environment** before starting
✅ Shows **access URLs** in output
✅ Provides **stop script** for cleanup

### Migrating your workflow

**Old way**:
```bash
python3 start_gui.py
```

**New way**:
```bash
./start_gui.sh
# Services run in background
# Use ./stop_services.sh to stop
```

## Version Information

- **Script Version**: 2.0.0-multi-service
- **Created**: December 12, 2025
- **Python Version**: 3.11.14
- **Virtual Environment**: `.venv311`
- **Tested on**: macOS (zsh shell)


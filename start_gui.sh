#!/bin/bash
# LogAI Full Stack Startup Script (GUI + DB Gateway)
# This script starts both the Dash GUI application and the DB Gateway microservice
# 
# Usage: ./start_gui.sh [--no-gateway] [--debug]
# Example: ./start_gui.sh                  # Start both services
#          ./start_gui.sh --no-gateway     # Start GUI only
#          ./start_gui.sh --debug          # Start with debug output

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Parse command line arguments
START_GATEWAY=true
DEBUG_MODE=false
while [[ $# -gt 0 ]]; do
    case $1 in
        --no-gateway)
            START_GATEWAY=false
            shift
            ;;
        --debug)
            DEBUG_MODE=true
            shift
            ;;
        *)
            shift
            ;;
    esac
done

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║       LogAI Full Stack (GUI + DB Gateway) Startup         ║${NC}"
echo -e "${BLUE}║              Version 2.0.0-multi-service                 ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Configuration
LOGAI_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
LOGAI_SUBDIR="${LOGAI_ROOT}/logai"
VENV_PATH="${LOGAI_ROOT}/.venv311"
TESTLOGS_DIR="${LOGAI_DATA_DIR:-${HOME}/logai-data/testlogs}"
DB_GATEWAY_URL="${DB_GATEWAY_URL:-http://localhost:9000}"
DASH_HOST="${DASH_HOST:-127.0.0.1}"
DASH_PORT="${DASH_PORT:-8050}"
DB_GATEWAY_PORT="${DB_GATEWAY_PORT:-9000}"
LOG_DIR="${HOME}/.logai"
PID_FILE="${LOG_DIR}/services.pid"

# Create log directory if it doesn't exist
mkdir -p "${LOG_DIR}"

echo -e "${YELLOW}[INFO]${NC} Configuration:"
echo "  Root Directory: ${LOGAI_ROOT}"
echo "  Virtual Env: ${VENV_PATH}"
echo "  Test Logs Dir: ${TESTLOGS_DIR}"
echo "  DB Gateway URL: ${DB_GATEWAY_URL}"
echo "  Dash Server: ${DASH_HOST}:${DASH_PORT}"
echo "  Log Directory: ${LOG_DIR}"
if [ "$START_GATEWAY" = true ]; then
    echo "  Start DB Gateway: ${GREEN}YES${NC}"
else
    echo "  Start DB Gateway: ${RED}NO${NC}"
fi
echo ""

# Step 1: Validate environment
echo -e "${YELLOW}[STEP 1/5]${NC} Validating environment..."

# Check if root directory exists
if [ ! -d "${LOGAI_ROOT}" ]; then
    echo -e "${RED}[ERROR]${NC} Root directory not found: ${LOGAI_ROOT}"
    exit 1
fi

# Check if logai subdirectory exists
if [ ! -d "${LOGAI_SUBDIR}" ]; then
    echo -e "${RED}[ERROR]${NC} Logai directory not found: ${LOGAI_SUBDIR}"
    echo "Please ensure you are in the correct root directory."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "${VENV_PATH}" ]; then
    echo -e "${RED}[ERROR]${NC} Virtual environment not found: ${VENV_PATH}"
    echo -e "${YELLOW}[HELP]${NC} Create it with:"
    echo "  cd ${LOGAI_ROOT}"
    echo "  python3 -m venv .venv311"
    echo "  source .venv311/bin/activate"
    echo "  pip install -e ."
    exit 1
fi

# Check if test logs directory exists (warning only)
if [ ! -d "${TESTLOGS_DIR}" ]; then
    echo -e "${YELLOW}[WARN]${NC} Test logs directory not found: ${TESTLOGS_DIR}"
fi

echo -e "${GREEN}✓${NC} Environment validation passed"
echo ""

# Step 2: Activate virtual environment
echo -e "${YELLOW}[STEP 2/5]${NC} Activating virtual environment..."
source "${VENV_PATH}/bin/activate"
echo -e "${GREEN}✓${NC} Virtual environment activated"
echo ""

# Step 3: Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${YELLOW}[STEP 3/5]${NC} Python version: ${PYTHON_VERSION}"
if [[ ! "${PYTHON_VERSION}" =~ ^3\. ]]; then
    echo -e "${RED}[ERROR]${NC} Python 3.x is required. Found: ${PYTHON_VERSION}"
    exit 1
fi
echo -e "${GREEN}✓${NC} Python version OK"
echo ""

# Step 4: Set environment variables
echo -e "${YELLOW}[STEP 4/5]${NC} Setting environment variables..."
export PYTHONPATH="${LOGAI_ROOT}"
export LOGAI_DATA_DIR="${TESTLOGS_DIR}"
export DB_GATEWAY_URL="${DB_GATEWAY_URL}"

echo "  PYTHONPATH=${PYTHONPATH}"
echo "  LOGAI_DATA_DIR=${LOGAI_DATA_DIR}"
echo "  DB_GATEWAY_URL=${DB_GATEWAY_URL}"
echo -e "${GREEN}✓${NC} Environment variables set"
echo ""

# Step 5: Start Services
echo -e "${YELLOW}[STEP 5/5]${NC} Starting services..."
echo ""

# Kill any existing processes on our ports
echo -e "${CYAN}→${NC} Checking for existing processes on ports ${DB_GATEWAY_PORT} and ${DASH_PORT}..."
lsof -ti:${DB_GATEWAY_PORT} 2>/dev/null | xargs kill -9 2>/dev/null || true
lsof -ti:${DASH_PORT} 2>/dev/null | xargs kill -9 2>/dev/null || true
sleep 1

# Array to track PIDs
declare -a PIDS

# Start DB Gateway if requested
if [ "$START_GATEWAY" = true ]; then
    echo -e "${MAGENTA}[DB Gateway]${NC} Starting on ${DB_GATEWAY_URL}..."
    cd "${LOGAI_ROOT}"
    nohup python3 db_gateway/app.py > "${LOG_DIR}/db_gateway.log" 2>&1 &
    GATEWAY_PID=$!
    PIDS+=($GATEWAY_PID)
    echo -e "${GREEN}✓${NC} DB Gateway started (PID: ${GATEWAY_PID})"
    echo "  Log: ${LOG_DIR}/db_gateway.log"
    sleep 3  # Give gateway time to start
    
    # Test if DB Gateway is running
    if lsof -i :${DB_GATEWAY_PORT} > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} DB Gateway is accessible at ${DB_GATEWAY_URL}"
    else
        echo -e "${YELLOW}[WARN]${NC} DB Gateway may not have started. Check log: ${LOG_DIR}/db_gateway.log"
    fi
    echo ""
fi

# Start GUI Application
echo -e "${MAGENTA}[GUI]${NC} Starting Dash GUI on ${DASH_HOST}:${DASH_PORT}..."
cd "${LOGAI_SUBDIR}"
nohup python3 -m gui.application > "${LOG_DIR}/gui.log" 2>&1 &
GUI_PID=$!
PIDS+=($GUI_PID)
echo -e "${GREEN}✓${NC} GUI Application started (PID: ${GUI_PID})"
echo "  Log: ${LOG_DIR}/gui.log"
sleep 2  # Give GUI time to start

# Test if GUI is running
if lsof -i :${DASH_PORT} > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} GUI is accessible at http://${DASH_HOST}:${DASH_PORT}/"
else
    echo -e "${YELLOW}[WARN]${NC} GUI may not have started. Check log: ${LOG_DIR}/gui.log"
fi

echo ""

# Save PIDs to file for later stopping
{
    if [ "$START_GATEWAY" = true ]; then
        echo "GATEWAY_PID=${GATEWAY_PID}"
    fi
    echo "GUI_PID=${GUI_PID}"
} > "${PID_FILE}"

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✓ LogAI Full Stack is now running!${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
if [ "$START_GATEWAY" = true ]; then
    echo -e "  ${CYAN}DB Gateway${NC}: ${DB_GATEWAY_URL}"
    echo -e "     Log: ${LOG_DIR}/db_gateway.log"
    echo ""
fi
echo -e "  ${CYAN}GUI Application${NC}: http://${DASH_HOST}:${DASH_PORT}/"
echo -e "     Log: ${LOG_DIR}/gui.log"
echo ""
echo -e "  ${CYAN}PID File${NC}: ${PID_FILE}"
echo ""
echo -e "To stop the services, run:"
echo -e "  ${BLUE}./stop_services.sh${NC}"
echo ""
echo "To view logs:"
if [ "$START_GATEWAY" = true ]; then
    echo -e "  ${BLUE}tail -f ${LOG_DIR}/db_gateway.log${NC}"
fi
echo -e "  ${BLUE}tail -f ${LOG_DIR}/gui.log${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Wait for services
echo "Services running in background. Press Ctrl+C to stop."
wait

#!/bin/bash
# LogAI Services Stop Script
# This script gracefully stops the DB Gateway and GUI services
# 
# Usage: ./stop_services.sh [--force]
# Example: ./stop_services.sh          # Graceful stop
#          ./stop_services.sh --force  # Force kill

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Parse command line arguments
FORCE_KILL=false
while [[ $# -gt 0 ]]; do
    case $1 in
        --force)
            FORCE_KILL=true
            shift
            ;;
        *)
            shift
            ;;
    esac
done

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║           LogAI Services Stop Script                      ║${NC}"
echo -e "${BLUE}║              Version 2.0.0-multi-service                 ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Configuration
LOGAI_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
LOG_DIR="${HOME}/.logai"
PID_FILE="${LOG_DIR}/services.pid"

echo -e "${YELLOW}[INFO]${NC} Configuration:"
echo "  Log Directory: ${LOG_DIR}"
echo "  PID File: ${PID_FILE}"
if [ "$FORCE_KILL" = true ]; then
    echo "  Stop Mode: ${RED}FORCE KILL${NC}"
else
    echo "  Stop Mode: ${GREEN}GRACEFUL${NC}"
fi
echo ""

# Check if PID file exists
if [ ! -f "${PID_FILE}" ]; then
    echo -e "${YELLOW}[WARN]${NC} PID file not found: ${PID_FILE}"
    echo ""
    echo "Attempting to find running processes on ports 8050 and 9000..."
    echo ""
fi

# Try to stop via PID file first
if [ -f "${PID_FILE}" ]; then
    echo -e "${CYAN}→${NC} Reading PIDs from ${PID_FILE}..."
    source "${PID_FILE}"
    
    # Stop DB Gateway
    if [ ! -z "${GATEWAY_PID}" ]; then
        if kill -0 "${GATEWAY_PID}" 2>/dev/null; then
            echo -e "${MAGENTA}[DB Gateway]${NC} Stopping (PID: ${GATEWAY_PID})..."
            if [ "$FORCE_KILL" = true ]; then
                kill -9 "${GATEWAY_PID}" 2>/dev/null && echo -e "${GREEN}✓${NC} DB Gateway force killed" || echo -e "${RED}✗${NC} Failed to kill DB Gateway"
            else
                kill "${GATEWAY_PID}" 2>/dev/null && echo -e "${GREEN}✓${NC} DB Gateway gracefully stopped" || echo -e "${RED}✗${NC} Failed to stop DB Gateway"
            fi
        else
            echo -e "${YELLOW}[WARN]${NC} DB Gateway process (PID: ${GATEWAY_PID}) not found"
        fi
    fi
    
    # Stop GUI
    if [ ! -z "${GUI_PID}" ]; then
        if kill -0 "${GUI_PID}" 2>/dev/null; then
            echo -e "${MAGENTA}[GUI]${NC} Stopping (PID: ${GUI_PID})..."
            if [ "$FORCE_KILL" = true ]; then
                kill -9 "${GUI_PID}" 2>/dev/null && echo -e "${GREEN}✓${NC} GUI force killed" || echo -e "${RED}✗${NC} Failed to kill GUI"
            else
                kill "${GUI_PID}" 2>/dev/null && echo -e "${GREEN}✓${NC} GUI gracefully stopped" || echo -e "${RED}✗${NC} Failed to stop GUI"
            fi
        else
            echo -e "${YELLOW}[WARN]${NC} GUI process (PID: ${GUI_PID}) not found"
        fi
    fi
    echo ""
fi

# Also try to kill by port (in case PIDs are stale)
echo -e "${CYAN}→${NC} Checking for running processes on ports 8050 and 9000..."
echo ""

# Kill on port 9000 (DB Gateway)
if lsof -i :9000 > /dev/null 2>&1; then
    echo -e "${MAGENTA}[DB Gateway]${NC} Found process on port 9000"
    if [ "$FORCE_KILL" = true ]; then
        lsof -ti:9000 | xargs kill -9 2>/dev/null && echo -e "${GREEN}✓${NC} Killed process on port 9000" || echo -e "${RED}✗${NC} Failed to kill process on port 9000"
    else
        lsof -ti:9000 | xargs kill 2>/dev/null && echo -e "${GREEN}✓${NC} Stopped process on port 9000" || echo -e "${RED}✗${NC} Failed to stop process on port 9000"
    fi
else
    echo -e "${GREEN}✓${NC} No process on port 9000"
fi

# Kill on port 8050 (GUI)
if lsof -i :8050 > /dev/null 2>&1; then
    echo -e "${MAGENTA}[GUI]${NC} Found process on port 8050"
    if [ "$FORCE_KILL" = true ]; then
        lsof -ti:8050 | xargs kill -9 2>/dev/null && echo -e "${GREEN}✓${NC} Killed process on port 8050" || echo -e "${RED}✗${NC} Failed to kill process on port 8050"
    else
        lsof -ti:8050 | xargs kill 2>/dev/null && echo -e "${GREEN}✓${NC} Stopped process on port 8050" || echo -e "${RED}✗${NC} Failed to stop process on port 8050"
    fi
else
    echo -e "${GREEN}✓${NC} No process on port 8050"
fi

echo ""

# Clean up PID file
if [ -f "${PID_FILE}" ]; then
    rm "${PID_FILE}" && echo -e "${GREEN}✓${NC} PID file removed: ${PID_FILE}" || echo -e "${YELLOW}[WARN]${NC} Failed to remove PID file"
fi

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✓ All LogAI services have been stopped${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "To restart the services, run:"
echo -e "  ${BLUE}./start_gui.sh${NC}"
echo ""

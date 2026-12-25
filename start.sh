#!/bin/bash
# Start the LogAI GUI application
# This script uses the virtualenv's python to avoid numpy source directory issues

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_PATH="${SCRIPT_DIR}/.venv311"

# Check if virtualenv exists
if [ ! -f "${VENV_PATH}/bin/python3" ]; then
    echo "ERROR: Virtualenv not found at ${VENV_PATH}"
    echo "Please create the virtualenv first"
    exit 1
fi

# Change to temp directory to avoid numpy source import issues
cd /tmp

# Run the start_gui.py script with the virtualenv's python
"${VENV_PATH}/bin/python3" "${SCRIPT_DIR}/start_gui.py" "$@"



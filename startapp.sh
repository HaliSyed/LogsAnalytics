source venv/bin/activate
export PYTHONPATH=.
# optional to quiet Matplotlib on macOS
export MPLCONFIGDIR=/tmp/logai-mpl

python3 -m gui.application


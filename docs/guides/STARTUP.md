# LogAI GUI Startup Guide

This guide provides instructions for starting the LogAI web-based GUI application.

## Quick Start

### Using the Startup Script (Recommended)

The easiest way to launch the GUI is using the provided startup script:

```bash
./start_gui.sh
```

This script will:
- Verify or create a Python virtual environment
- Install required dependencies
- Start the GUI application on `http://127.0.0.1:8050`

### Manual Setup

If you prefer manual setup, follow these steps:

#### 1. Activate Virtual Environment

```bash
# Create virtual environment (if not exists)
python3 -m venv venv

# Activate the virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

#### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

If `requirements.txt` is not in the root directory, install the GUI dependencies:

```bash
pip install dash plotly pandas numpy scikit-learn
```

#### 3. Start the Application

```bash
cd gui
python application.py
```

## Accessing the GUI

Once started, the GUI is accessible at:

**URL:** `http://127.0.0.1:8050`

## Features

The LogAI GUI provides:

- **Log Analysis**: Analyze and visualize log files
- **Pattern Recognition**: Identify anomalies and patterns in logs
- **Interactive Dashboard**: Real-time log insights
- **Data Visualization**: Charts and graphs for log analysis
- **Clustering**: Group similar log entries together

## Troubleshooting

### Port Already in Use

If port 8050 is already in use, you can modify the port in `gui/application.py`:

```python
if __name__ == '__main__':
    app.run_server(debug=False, port=8051)  # Change port number
```

### Module Not Found Errors

Ensure your virtual environment is activated and all dependencies are installed:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Permission Denied (start_gui.sh)

Make the script executable:

```bash
chmod +x start_gui.sh
```

### Application Won't Start

Check for these common issues:

1. **Python version**: Ensure you're using Python 3.8 or higher
   ```bash
   python3 --version
   ```

2. **Missing dependencies**: Install all required packages
   ```bash
   pip install dash dash-bootstrap-components plotly pandas numpy scikit-learn
   ```

3. **Port conflicts**: Check if port 8050 is in use
   ```bash
   lsof -i :8050
   ```

4. **Virtual environment issues**: Recreate the virtual environment
   ```bash
   rm -rf venv
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## Stopping the Application

To stop the GUI application:

1. Press `Ctrl+C` in the terminal where the application is running
2. Deactivate the virtual environment: `deactivate`

## Project Structure

```
logai/
├── gui/
│   ├── application.py          # Main Flask/Dash application
│   ├── file_manager.py         # Log file handling
│   ├── config.py              # Configuration settings
│   ├── callbacks/             # Dash callback handlers
│   ├── pages/                 # Multi-page components
│   ├── assets/                # CSS and JavaScript
│   └── uploaded_files/        # Temporary upload directory
└── start_gui.sh              # Startup script
```

## Configuration

The GUI can be configured by editing `gui/application.py` or `gui/config.py`:

- **Debug Mode**: Set `debug=True/False` in the Flask app initialization
- **Port**: Modify the port number in the `app.run_server()` call
- **Host**: Change from localhost to `0.0.0.0` for network access

## API Integration

If you need to integrate with other LogAI modules:

1. Check the import statements in `gui/application.py`
2. Ensure required LogAI modules are in the Python path
3. Configure database connections in `gui/config.py`

## Advanced Usage

### Running with Production Server

For production deployments, use a proper WSGI server:

```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:8050 gui.application:app
```

### Docker Support

To run the GUI in Docker:

```bash
docker build -t logai-gui .
docker run -p 8050:8050 logai-gui
```

## Performance Tips

- Use the cluster analysis on moderate-sized log files (< 100MB)
- Enable caching for repeated analysis
- Monitor memory usage for large datasets
- Consider using log sampling for real-time analysis

## Support

For issues or questions:

1. Check the logs in the terminal output
2. Review the `logai/logs/` directory for application logs
3. Consult the main [README.md](README.md) for general information
4. See [contribute.md](contribute.md) for contribution guidelines

## Next Steps

- Upload a log file to the GUI
- Explore different analysis options
- Configure custom patterns
- Export analysis results

---

**Last Updated**: December 10, 2025
**Version**: 1.0.0

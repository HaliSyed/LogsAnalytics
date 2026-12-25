# LogAI - Log Analytics and Intelligence Platform

> **Version 2.1.0** | A comprehensive framework for log analysis, anomaly detection, and intelligent log processing

[![License: BSD 3-Clause](https://img.shields.io/badge/License-BSD_3--Clause-blue.svg)](LICENSE.txt)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Status](https://img.shields.io/badge/status-stable-brightgreen)]()

## 📋 Table of Contents

- [Introduction](#introduction)
- [Key Features](#key-features)
- [System Requirements](#system-requirements)
- [Installation](#installation)
  - [Quick Start](#quick-start)
  - [Docker Deployment](#docker-deployment)
  - [Manual Installation](#manual-installation)
  - [GPU Support](#gpu-support)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
  - [GUI Mode](#gui-mode)
  - [Command Line](#command-line)
- [Supported Log Types](#supported-log-types)
- [CSV/Custom File Parsing](#csvcustom-file-parsing)
- [Database Connections](#database-connections)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [License](#license)

---

## Introduction

**LogAI** is a unified, open-source framework for intelligent log analytics. It provides out-of-the-box solutions for:

- 📊 **Log Parsing** - Automatic parsing of unstructured log files
- 🔍 **Log Clustering** - Group similar log entries intelligently
- 🚨 **Anomaly Detection** - Detect unusual patterns in logs (time-series, ML, deep learning)
- 📈 **Log Summarization** - Extract actionable insights from large log datasets
- 🔄 **Data Loading** - Support for multiple log formats and database sources
- 🎯 **OpenTelemetry Compatible** - Industry-standard telemetry data model

LogAI adopts the **OpenTelemetry data model** for compatibility with various log management platforms and provides an interactive **Web GUI** for data exploration and analysis.

---

## Key Features

✅ **Unified Log Processing Pipeline**
- Automatic format detection and parsing
- Support for 10+ log formats (Cassandra, HDFS, Apache, Nginx, etc.)
- Custom CSV/TSV file support with auto-detection

✅ **Multiple Anomaly Detection Algorithms**
- Time-series based (LSTM, Isolation Forest)
- Traditional ML (Isolation Forest, Local Outlier Factor)
- Deep Learning (Neural Networks, Transformers)

✅ **Web-Based GUI Dashboard**
- Interactive analysis and visualization
- Real-time log streaming
- Pattern detection and clustering
- Database connection management

✅ **Enterprise Features**
- Credential encryption for database connections
- Support for multiple database backends (MySQL, PostgreSQL, MongoDB, Cassandra)
- Batch processing and large file support
- OpenTelemetry integration

✅ **Developer Friendly**
- Modular architecture
- Easy integration with existing pipelines
- Comprehensive Python API
- Well-documented examples

---

## System Requirements

### Minimum Requirements
- **OS**: Linux, macOS, or Windows (WSL2 recommended)
- **Python**: 3.10, 3.11, 3.12, or 3.13 (3.11 recommended)
- **RAM**: 4 GB minimum, 8 GB recommended
- **Disk**: 2 GB for installation + models
- **CPU**: 2+ cores

### Recommended Configuration
- **OS**: Linux (Ubuntu 20.04+, CentOS 8+)
- **Python**: 3.11
- **RAM**: 16 GB+
- **Disk**: SSD with 10+ GB free space
- **GPU**: NVIDIA GPU with CUDA 11.8+ (optional, for deep learning)

### Python Version Support
```
Supported:     3.10, 3.11, 3.12, 3.13
Recommended:   3.11
Not Supported: < 3.10, >= 3.14
```

---

## Installation

### Quick Start (Recommended)

1. **Clone the repository**
```bash
git clone https://github.com/salesforce/logai.git
cd logai
```

2. **Create virtual environment**
```bash
# Python 3.11 (recommended)
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
# Upgrade pip
pip install --upgrade pip

# Install core + GUI
pip install -r requirements.txt

# OR install from setup.py (includes all extras)
pip install -e ".[gui,deep-learning]"
```

4. **Configure environment**
```bash
# Copy example configuration
cp .env.example .env

# Edit .env with your settings
nano .env
```

5. **Download NLTK data (one-time setup)**
```bash
python3 << 'EOF'
import nltk
nltk.download('punkt')
nltk.download('punkt_tab')
print("✅ NLTK data downloaded successfully!")
EOF
```

6. **Start the GUI**
```bash
python3 start_gui.py
```

Access the application at: **http://127.0.0.1:8050/**

---

### Docker Deployment

#### Using Docker Compose (Recommended)

1. **Clone repository**
```bash
git clone https://github.com/salesforce/logai.git
cd logai
```

2. **Build and start containers**
```bash
docker-compose up -d
```

3. **Access the application**
```
GUI: http://localhost:8050/
API: http://localhost:8050/api
```

#### Using Standalone Docker

```bash
# Build image
docker build -t logai:2.1.0 .

# Run container
docker run -d \
  --name logai \
  -p 8050:8050 \
  -v $(pwd)/data:/data \
  -e LOGAI_DATA_DIR=/data \
  logai:2.1.0

# Access at http://localhost:8050/
```

---

### Manual Installation (Advanced)

1. **Install system dependencies**

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install -y \
  python3.11 python3.11-dev python3.11-venv \
  build-essential libssl-dev libffi-dev \
  graphviz git curl wget
```

**macOS:**
```bash
brew install python@3.11 graphviz
```

**CentOS/RHEL:**
```bash
sudo yum install -y \
  python311 python311-devel \
  gcc gcc-c++ make libffi-devel openssl-devel \
  graphviz git
```

2. **Create and activate virtual environment**
```bash
python3.11 -m venv venv
source venv/bin/activate
```

3. **Install Python dependencies**
```bash
pip install --upgrade pip wheel setuptools
pip install -r requirements.txt
```

4. **Initialize data directories**
```bash
mkdir -p logs data models
chmod 755 logs data models
```

5. **Download models and NLTK data**
```bash
python3 -c "
import nltk
nltk.download('punkt')
nltk.download('punkt_tab')
print('NLTK data ready!')
"
```

---

### GPU Support (Optional)

For deep learning with GPU acceleration:

```bash
# Install GPU-enabled packages
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Or let the installer auto-detect
pip install torch torchvision torchaudio
```

Then set in `.env`:
```
USE_GPU=True
CUDA_DEVICE=0
```

---

## Configuration

### Environment Variables

Create a `.env` file (copy from `.env.example`):

```bash
cp .env.example .env
```

**Key Configuration Options:**

| Variable | Description | Default |
|----------|-------------|---------|
| `DASH_HOST` | Server hostname | `127.0.0.1` |
| `DASH_PORT` | Server port | `8050` |
| `LOGAI_DATA_DIR` | Data directory | `/tmp/logai_data` |
| `DB_GATEWAY_URL` | Database gateway URL | `http://localhost:9000` |
| `USE_GPU` | Enable GPU for ML | `False` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `MAX_LOG_LINES` | Max lines per file | `1000000` |

See `.env.example` for all available options.

---

## Running the Application

### GUI Mode (Recommended)

**Start the server:**
```bash
python3 start_gui.py
```

**Expected output:**
```
[INFO] Using virtualenv: /path/to/venv311

================================================================================
Hello, LogAI Dashboard - powered by Haider Ali Syed
 * Running on http://127.0.0.1:8050
================================================================================
```

**Access in browser:**
- Dashboard: http://127.0.0.1:8050/
- Analyze: http://127.0.0.1:8050/analyze
- Settings: http://127.0.0.1:8050/config

### Command Line

**Python API Usage:**
```python
from logai.applications import AutoLogSummarization

# Initialize application
app = AutoLogSummarization()

# Run analysis
result = app.run(
    log_file="path/to/logfile.log",
    algorithm="DRAIN",
    num_clusters=10
)

print(result)
```

---

## Supported Log Types

LogAI automatically detects and parses logs from:

| Log Type | Format | Detection |
|----------|--------|-----------|
| **Cassandra** | Structured Java | Auto ✅ |
| **HDFS** | Distributed Filesystem | Auto ✅ |
| **BGL** | Supercomputer Logs | Auto ✅ |
| **HPC** | High Performance Computing | Auto ✅ |
| **Apache** | Web Server Logs | Auto ✅ |
| **Syslog** | System Logs | Auto ✅ |
| **Custom CSV** | User-defined | Manual ✅ |
| **TSV** | Tab-separated | Manual ✅ |
| **SQL Export** | Database Export | Manual ✅ |

---

## CSV/Custom File Parsing

### Automatic Column Detection

LogAI automatically detects:
- ✅ Column names from header row
- ✅ Delimiter (comma, tab, semicolon, pipe)
- ✅ Timestamp columns
- ✅ Message/body columns
- ✅ Attribute columns

### Using Custom CSV Files

1. **Upload CSV** → `Analyze` → Log Type: `Custom`
2. **Check "Detected Columns Preview"** - shows auto-detected structure
3. **Click "Use detected columns"** if preview is correct
4. **Select Parsing Algorithm** (DRAIN, IPLoM, AEL) and **Run**

### Custom Column Mapping

For advanced mapping, create a JSON config:

**File:** `logai/logai/dataloader/openset_configs/my_format.json`
```json
{
  "log_type": "my_app_logs",
  "dimensions": {
    "timestamp": ["date", "time"],
    "body": ["message", "error_msg"],
    "attributes": ["level", "component", "user"],
    "span_id": ["request_id", "trace_id"]
  },
  "reader_args": {
    "sep": ",",
    "header": 0
  }
}
```

Then restart the app - your format appears in the dropdown automatically!

---

## Database Connections

### Supported Databases

- ✅ **MySQL** - Port 3306
- ✅ **PostgreSQL** - Port 5432
- ✅ **MongoDB** - Port 27017
- ✅ **Cassandra** - Port 9042

### Adding a Database Connection

1. Go to **Settings** → **DB Connections**
2. Click **"Add Connection"**
3. Fill in database details
4. Test connection
5. Credentials are encrypted automatically

**Credentials are encrypted** using AES-256 encryption and stored securely.

---

## Troubleshooting

### Common Issues and Solutions

#### 1. **Port Already in Use**
```bash
# Change port in .env
DASH_PORT=8051

# Or kill existing process
lsof -i :8050
kill -9 <PID>
```

#### 2. **NLTK Data Missing**
```bash
python3 -c "
import nltk
nltk.download('punkt')
nltk.download('punkt_tab')
"
```

#### 3. **CSV Columns Not Detecting**
- Ensure CSV has header row (column names in first row)
- Check delimiter is standard (comma, tab, semicolon)
- Try smaller CSV sample first (5-10 rows)
- Create custom config for special formats

#### 4. **Memory Issues with Large Files**
```bash
# Adjust batch size in .env
BATCH_SIZE=5000  # Smaller = less memory

# Or set max lines
MAX_LOG_LINES=100000
```

#### 5. **GPU Not Being Used**
```bash
# Verify GPU installation
python3 -c "import torch; print(torch.cuda.is_available())"

# Enable in .env
USE_GPU=True
CUDA_DEVICE=0
```

#### 6. **Database Connection Fails**
- Verify database is running and accessible
- Check credentials in `.env`
- Ensure firewall allows connection
- Test manually: `mysql -h localhost -u user -p`

### Debug Mode

Enable verbose logging:
```bash
# In .env
DEBUG=True
LOG_LEVEL=DEBUG

# Or export environment variable
export FLASK_ENV=development
python3 start_gui.py
```

---

## Development

### Setting Up Development Environment

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Clone and navigate
git clone https://github.com/salesforce/logai.git
cd logai
source venv/bin/activate
```

### Running Tests

```bash
# Run all tests
pytest

# With coverage
pytest --cov=logai --cov-report=html

# Specific test file
pytest tests/test_parsing.py -v
```

### Building Documentation

```bash
cd docs
make html
# Documentation available in docs/_build/html/index.html
```

### Code Quality

```bash
# Format code
black .
isort .

# Check quality
flake8 .
mypy logai/
```

---

## Performance Tuning

### For Large Log Files (>1GB)

```bash
# .env configuration
MAX_LOG_LINES=500000
BATCH_SIZE=50000
LOG_CACHE_SIZE=10000
```

### For Real-time Streaming

```bash
# Enable streaming mode
STREAMING_MODE=True
STREAMING_BATCH_SIZE=1000
STREAMING_TIMEOUT=30
```

### For Production Deployment

```bash
# Use production WSGI server
pip install gunicorn

# Run with gunicorn
gunicorn --workers 4 --threads 2 --bind 0.0.0.0:8050 gui.application:server
```

---

## Deployment Checklist

Before deploying to production:

- [ ] Python 3.10+ installed and verified
- [ ] Virtual environment created and activated
- [ ] Dependencies installed from `requirements.txt`
- [ ] `.env` file configured with production values
- [ ] NLTK data downloaded
- [ ] Database connections configured
- [ ] Data directories created (`logs/`, `data/`, `models/`)
- [ ] Firewall rules allow port access
- [ ] System has adequate disk space
- [ ] SSL/TLS configured (if needed)
- [ ] Backups configured for data
- [ ] Monitoring set up for uptime

---

## License

LogAI is licensed under the **BSD 3-Clause License**. See [LICENSE.txt](LICENSE.txt) for details.

```
Copyright (c) 2023 Salesforce.com, inc.
All rights reserved.
SPDX-License-Identifier: BSD-3-Clause
```

---

## Citation

If you use LogAI in your research, please cite:

```bibtex
@software{logai2023,
  author = {Cheng, Qian and Saha, Amrita and Yang, Wenzhuo and Liu, Chenghao and Woo, Gerald and Sahoo, Doyen and Hoi, Steven},
  title = {LogAI: A Library for Log Analytics and Intelligence},
  year = {2023},
  url = {https://github.com/salesforce/logai}
}
```

---

## Support & Contributing

- **Issues & Bugs**: [GitHub Issues](https://github.com/salesforce/logai/issues)
- **Discussions**: [GitHub Discussions](https://github.com/salesforce/logai/discussions)
- **Contributing**: See [contribute.md](contribute.md)
- **Security**: See [SECURITY.md](SECURITY.md)

---

## Acknowledgments

LogAI was developed by Salesforce Research and is maintained as an open-source project. We thank all contributors and users for their feedback and support.

---

**Made with ❤️ by [Salesforce Research](https://www.salesforce.com/research/)**

**Current Version**: 2.1.0 | **Last Updated**: December 12, 2025

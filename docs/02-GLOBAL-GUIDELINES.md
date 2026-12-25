# Global Developer Guidelines

## 🎯 Purpose

This document establishes essential rules, best practices, and guidelines that **ALL developers** must follow when contributing to LogAI. These guidelines ensure code quality, maintainability, security, and team coherence.

## 📋 Table of Contents

1. [Core Principles](#core-principles)
2. [DO's - Things You MUST Do](#dos---things-you-must-do)
3. [DON'Ts - Things You MUST NOT Do](#donts---things-you-must-not-do)
4. [Code Standards](#code-standards)
5. [Naming Conventions](#naming-conventions)
6. [File Organization](#file-organization)
7. [Before You Commit](#before-you-commit)

## 🧭 Core Principles

### 1. **Modularity**
> Write code in isolated, independent modules that can be understood, tested, and maintained separately.

- Each module has ONE responsibility
- Modules communicate through clear interfaces
- Avoid tight coupling between modules

### 2. **Simplicity**
> Simple code is better than clever code. Future developers (including you) will thank you.

- Use clear variable names
- Add comments for "why", not "what"
- Avoid nested complexity

### 3. **Safety**
> Assume the user input is wrong. Validate everything.

- Validate all inputs
- Handle exceptions gracefully
- Never trust file paths or user data

### 4. **Consistency**
> Follow established patterns. Consistency makes code predictable.

- Use existing patterns as templates
- Follow PEP 8 for Python
- Match the style of surrounding code

### 5. **Documentation**
> Code without documentation is code waiting to break someone's day.

- Document public functions
- Explain non-obvious logic
- Update docs when changing code

## ✅ DO's - Things You MUST Do

### ✅ Configuration Management

```python
# DO: Use WorkFlowConfig for all configurations
from logai.applications.application_interfaces import WorkFlowConfig
from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig

config = WorkFlowConfig(
    open_set_data_loader_config=OpenSetDataLoaderConfig(
        filepath="/path/to/log",
        dataset_name="BGL"
    ),
    # ... other configs ...
)

# DO: Store reusable settings in YAML files
# config.yaml
data_loader:
  filepath: /data/logs/BGL.log
  dataset_name: BGL

# Then load:
config = WorkFlowConfig.from_dict(yaml.safe_load(open('config.yaml')))
```

### ✅ Error Handling

```python
# DO: Handle exceptions gracefully with informative messages
try:
    result = perform_operation()
except FileNotFoundError as e:
    logger.error(f"Log file not found: {e}")
    return {"error": "Unable to read log file"}
except ValueError as e:
    logger.error(f"Invalid parameter: {e}")
    return {"error": "Invalid configuration"}
except Exception as e:
    logger.exception(f"Unexpected error: {e}")
    return {"error": "An unexpected error occurred"}

# DO: Use try-except for specific exceptions
try:
    data = pd.read_csv(filepath)
except pd.errors.ParserError:
    # Handle parsing error
    pass
except FileNotFoundError:
    # Handle missing file
    pass
```

### ✅ Data Handling

```python
# DO: Use pandas operations correctly
import pandas as pd

# DO: Make explicit copies when modifying filtered data
df_copy = df[df['status'] == 'error'].copy()
df_copy.loc[:, 'processed'] = True

# DO: Use .loc[] for safe assignments
df.loc[df['value'] > 100, 'category'] = 'high'

# DO: Validate data types
if not isinstance(data, pd.DataFrame):
    raise TypeError("Expected DataFrame")

# DO: Handle missing values explicitly
df = df.dropna()  # Remove rows with NaN
df = df.fillna(0)  # Replace NaN with 0
```

### ✅ Callback Design (Dash)

```python
# DO: Use @callback decorator consistently
from dash import callback, Input, Output, State

@callback(
    Output("component-id", "property"),
    Input("trigger-id", "property"),
    State("state-id", "property"),
    allow_duplicate=True,  # DO: Set if output is shared
)
def my_callback(trigger_val, state_val):
    """DO: Add docstring explaining purpose and return value"""
    try:
        result = process_data(trigger_val, state_val)
        return result
    except Exception as e:
        logger.error(f"Callback error: {e}")
        return html.Div(f"Error: {str(e)}")

# DO: Use dash.callback_context for conditional logic
ctx = dash.callback_context
if ctx.triggered:
    prop_id = ctx.triggered[0]["prop_id"].split(".")[0]
    if prop_id == "button-id":
        # Button was clicked
        return process_button_click()
    elif prop_id == "input-id":
        # Input changed
        return process_input_change()
```

### ✅ File Operations

```python
# DO: Use FileManager for file paths
from logai.gui.file_manager import FileManager

file_manager = FileManager()
file_path = os.path.join(file_manager.base_directory, filename)

# DO: Validate file exists
if not os.path.exists(file_path):
    raise FileNotFoundError(f"File not found: {filename}")

# DO: Validate file is in allowed directory
if not file_path.startswith(file_manager.base_directory):
    raise PermissionError("Access denied")
```

### ✅ Code Quality

```python
# DO: Add docstrings to functions
def process_logs(filepath: str, dataset_name: str) -> pd.DataFrame:
    """
    Load and process logs from file.
    
    Args:
        filepath: Path to log file
        dataset_name: Name of dataset (BGL, HDFS, etc.)
        
    Returns:
        DataFrame with processed logs
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If dataset_name is invalid
    """
    # Implementation
    pass

# DO: Use type hints
def cluster_logs(
    data: pd.DataFrame,
    algorithm: str = "kmeans",
    n_clusters: int = 10
) -> np.ndarray:
    """Cluster log messages"""
    pass

# DO: Use meaningful variable names
# ✅ Good
error_count = len(errors)
processing_time_ms = end_time - start_time

# ❌ Bad
ec = len(e)
pt = t2 - t1

# DO: Add comments for "why", not "what"
# ✅ Good
# Skip first line because it's always the header
for line in lines[1:]:
    process(line)

# ❌ Bad
for line in lines[1:]:  # Loop through lines starting at 1
    process(line)
```

### ✅ Testing

```python
# DO: Write tests for new features
import pytest

def test_clustering_basic():
    """Test that clustering produces valid results"""
    config = WorkFlowConfig(...)
    clustering = LogClustering(config)
    clustering.execute()
    
    assert clustering.clusters is not None
    assert not clustering.clusters.empty
    assert len(clustering.clusters) > 0

# DO: Test edge cases
def test_clustering_empty_data():
    """Test clustering with empty dataset"""
    with pytest.raises(ValueError):
        clustering.execute_on_empty_data()

# DO: Test error conditions
def test_invalid_algorithm():
    """Test error handling for invalid algorithm"""
    config.clustering_config.algo_name = "invalid_algo"
    with pytest.raises(ValueError):
        clustering.execute()
```

### ✅ Logging

```python
import logging

logger = logging.getLogger(__name__)

# DO: Use appropriate log levels
logger.debug("Starting clustering process")    # Debug info
logger.info("Clustering completed")            # Important events
logger.warning("Using default parameters")    # Potential issues
logger.error("Failed to load file")            # Error conditions
logger.exception("Exception occurred")         # Exception with traceback

# DO: Include context in log messages
logger.info(f"Processing file: {filepath} with algorithm: {algo}")
logger.error(f"Failed to parse log at line {line_num}: {error_msg}")
```

## ❌ DON'Ts - Things You MUST NOT Do

### ❌ Core Files - DO NOT MODIFY Without Discussion

These files are core infrastructure. **Do not modify without explicit team approval:**

```
❌ logai/dataloader/data_loader.py
❌ logai/dataloader/openset_data_loader.py
❌ logai/applications/log_clustering.py
❌ logai/information_extraction/log_parser.py
❌ logai/algorithms/clustering_algo/*.py
```

**Why?** These are used by ALL modules. Changes affect everything and can break existing functionality.

**If you need to modify**: Create a new file, deprecate gradually, or discuss with team.

### ❌ Direct File I/O

```python
# ❌ WRONG: Direct file operations
with open('file.log', 'r') as f:
    data = f.read()

with open('~/data/log.txt') as f:
    content = f.read()

# ✅ CORRECT: Use DataLoader infrastructure
from logai.dataloader.openset_data_loader import OpenSetDataLoader
loader = OpenSetDataLoader(config)
logrecord = loader.load_data()
```

### ❌ Hardcoded File Paths

```python
# ❌ WRONG: Hardcoded paths
filepath = "<repo>/data/BGL.log"
filepath = "/home/user/logs/output.txt"
filepath = "C:\\Users\\logs\\file.log"

# ✅ CORRECT: Use FileManager
from logai.gui.file_manager import FileManager
file_manager = FileManager()
filepath = os.path.join(file_manager.base_directory, filename)
```

### ❌ Global State

```python
# ❌ WRONG: Global variables shared across callbacks
global_data = None
global_clusters = None

@callback(...)
def callback1():
    global global_data
    global_data = load_data()
    
@callback(...)
def callback2():
    global global_clusters
    global_clusters = global_data.clusters  # Depends on callback1!

# ✅ CORRECT: Pass data through callback parameters
@callback(
    Output("output-id", "children"),
    Input("trigger-id", "value"),
    State("data-id", "data"),
)
def my_callback(trigger_val, data):
    result = process(trigger_val, data)
    return result
```

### ❌ Importing Core Modules Incorrectly

```python
# ❌ WRONG: Relative imports without proper paths
from .log_pattern import LogPattern
from .clustering import Clustering

# ✅ CORRECT: Use proper relative paths
from ..demo.log_pattern import LogPattern
from ..demo.log_clustering import Clustering

# ✅ CORRECT: Use absolute imports
from logai.gui.demo.log_pattern import LogPattern
from logai.gui.demo.log_clustering import Clustering
```

### ❌ Modifying UI Layout from Callbacks

```python
# ❌ WRONG: Creating circular dependencies
@callback(
    Output("entire-layout", "children"),
    Input("trigger", "value")
)
def update_layout(val):
    return html.Div(...)  # This recreates everything!

# ✅ CORRECT: Update specific components
@callback(
    Output("content-div", "children"),
    Input("trigger", "value")
)
def update_content(val):
    return html.Div(...)

# ✅ CORRECT: Use Store component for shared data
@callback(
    Output("data-store", "data"),
    Input("process-button", "n_clicks")
)
def store_data(n_clicks):
    return {"result": process_data()}
```

### ❌ Silent Failures

```python
# ❌ WRONG: Catching all exceptions silently
try:
    result = risky_operation()
except Exception:
    pass  # Error is lost!

# ✅ CORRECT: Handle exceptions appropriately
try:
    result = risky_operation()
except FileNotFoundError as e:
    logger.error(f"File not found: {e}")
    return default_value
except ValueError as e:
    logger.error(f"Invalid value: {e}")
    raise  # Re-raise for caller to handle
except Exception as e:
    logger.exception(f"Unexpected error: {e}")
    raise
```

### ❌ Modifying Input Parameters

```python
# ❌ WRONG: Modifying function parameters (unexpected side effects)
def process_dataframe(df):
    df['new_col'] = 0  # Modifies the original!
    return df

# ✅ CORRECT: Create a copy first
def process_dataframe(df):
    df_copy = df.copy()
    df_copy['new_col'] = 0
    return df_copy
```

### ❌ Mixing Concerns

```python
# ❌ WRONG: One function doing everything
def analyze_logs(filepath, algo, n_clusters, output_file, log_level):
    # Load
    # Process
    # Analyze
    # Visualize
    # Save
    # Log
    pass

# ✅ CORRECT: Separate concerns
def load_logs(filepath):
    return OpenSetDataLoader(config).load_data()

def analyze_logs(data, algo, n_clusters):
    return LogClustering(config).analyze(data)

def save_results(results, output_file):
    results.to_csv(output_file)
```

## 📏 Code Standards

### Python Version
- **Minimum**: Python 3.11+
- **Target**: Python 3.11, 3.12

### Code Style
- **Standard**: PEP 8
- **Linter**: Flake8
- **Formatter**: Black

### Type Hints
```python
# DO: Use type hints for public functions
from typing import Dict, List, Optional, Tuple

def process_logs(
    data: pd.DataFrame,
    algorithm: str = "kmeans"
) -> Dict[str, Any]:
    """Process log data with specified algorithm"""
    pass

# DO: Use Optional for nullable values
def get_cluster_info(cluster_id: Optional[int] = None) -> Optional[Dict]:
    pass
```

### Docstrings
```python
# Standard: Google-style docstrings
def cluster_logs(data: pd.DataFrame, n_clusters: int) -> np.ndarray:
    """
    Cluster log messages using KMeans algorithm.
    
    This function processes log data and groups similar messages
    into clusters for easier analysis and pattern detection.
    
    Args:
        data: DataFrame containing log messages and features
        n_clusters: Number of clusters to create
        
    Returns:
        Array of cluster assignments for each log message
        
    Raises:
        ValueError: If n_clusters < 1
        TypeError: If data is not a DataFrame
        
    Example:
        >>> data = load_logs("file.log")
        >>> clusters = cluster_logs(data, n_clusters=10)
        >>> print(clusters)
    """
    pass
```

## 🏷 Naming Conventions

### Variables
```python
# Classes: PascalCase
class LogClustering:
    pass

# Functions/Methods: snake_case
def execute_clustering():
    pass

# Constants: UPPER_SNAKE_CASE
DEFAULT_N_CLUSTERS = 10
MAX_FILE_SIZE_MB = 1000

# Private: prefix with underscore
def _internal_function():
    pass

_private_variable = "not exported"
```

### Files and Directories
```
# Modules: lowercase with underscores
log_parser.py
data_loader.py
feature_extractor.py

# Directories: lowercase with underscores
logai/
information_extraction/
data_loader/
```

## 📂 File Organization

### Module Files
```python
# 1. Docstring
"""
This module handles log clustering.

Contains classes and functions for clustering similar log messages
using various algorithms (KMeans, DBSCAN, BIRCH).
"""

# 2. Imports (organized)
# Standard library
import os
import json
from typing import Dict, List

# Third-party
import pandas as pd
import numpy as np

# Local imports
from ..dataloader.openset_data_loader import OpenSetDataLoader
from ..utils.constants import LOGLINE

# 3. Constants
DEFAULT_ALGORITHM = "kmeans"
MAX_CLUSTERS = 1000

# 4. Classes
class LogClustering:
    pass

# 5. Functions
def process_data():
    pass

# 6. Main execution
if __name__ == "__main__":
    pass
```

## ✔️ Before You Commit

### Checklist

- [ ] Code follows PEP 8 style guide
- [ ] All functions have docstrings
- [ ] Type hints added to public functions
- [ ] Error handling with try-except blocks
- [ ] No hardcoded file paths
- [ ] No global state modifications
- [ ] Tests written and passing
- [ ] No print statements (use logging)
- [ ] Comments explain "why", not "what"
- [ ] Variable names are meaningful
- [ ] Core files not modified
- [ ] Documentation updated if needed
- [ ] Commit message is descriptive

### Pre-commit Commands

```bash
# Format code
black logai/

# Run linter
flake8 logai/

# Run tests
pytest tests/

# Type checking (optional)
mypy logai/

# Security checks
bandit -r logai/
```

## 📞 Questions?

If you're unsure about a guideline:
1. Check this document again
2. Look at existing similar code
3. Ask on GitHub Discussions
4. Discuss with the team

---

**Remember**: Guidelines exist to make development easier, not harder. They help us write better code together.

**Last Updated**: December 16, 2025
**Version**: 1.0
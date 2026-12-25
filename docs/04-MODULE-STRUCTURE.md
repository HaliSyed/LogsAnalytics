# Module Structure

Complete reference for LogAI's directory layout, module responsibilities, and file organization.

## Directory Tree

```
logai-main/
│
├── docs/                                    # 📖 Documentation
│   ├── README.md
│   ├── 01-PRODUCT-OVERVIEW.md
│   ├── 02-GLOBAL-GUIDELINES.md
│   ├── 03-SYSTEM-ARCHITECTURE.md
│   ├── 04-MODULE-STRUCTURE.md              # You are here
│   ├── 05-API-REFERENCE.md
│   ├── 06-DATA-FLOWS.md
│   ├── 07-MICROSERVICES.md
│   ├── ... (more documentation)
│   └── images/
│
├── logai/                                   # 🔧 Main Source Code
│
│   ├── __init__.py
│   ├── gui/                                 # 🎨 Web UI Layer
│   │   ├── __init__.py
│   │   ├── application.py                   # Main Dash app
│   │   ├── file_manager.py                  # File operations
│   │   │
│   │   ├── callbacks/                       # Callback handlers
│   │   │   ├── __init__.py
│   │   │   ├── clustering.py                # Clustering callbacks
│   │   │   ├── pattern.py                   # Pattern callbacks
│   │   │   ├── anomaly_detection.py         # Anomaly callbacks
│   │   │   └── utils.py                     # Callback utilities
│   │   │
│   │   ├── demo/                            # Application wrappers
│   │   │   ├── __init__.py
│   │   │   ├── log_clustering.py            # Clustering wrapper
│   │   │   ├── log_pattern.py               # Pattern wrapper
│   │   │   └── log_anomaly.py               # Anomaly wrapper
│   │   │
│   │   ├── pages/                           # Page layouts
│   │   │   ├── __init__.py
│   │   │   ├── clustering.py                # Clustering UI
│   │   │   ├── pattern.py                   # Pattern UI
│   │   │   ├── anomaly_detection.py         # Anomaly UI
│   │   │   └── utils.py                     # Layout utilities
│   │   │
│   │   └── assets/                          # Static files
│   │       ├── style.css                    # Custom styles
│   │       ├── fonts/                       # Font files
│   │       └── images/                      # Image assets
│   │
│   ├── dataloader/                          # 📥 Data Loading Layer
│   │   ├── __init__.py
│   │   ├── data_loader.py                   # Base loader class
│   │   ├── openset_data_loader.py           # OpenSet loader impl
│   │   ├── data_record.py                   # LogRecord structure
│   │   │
│   │   └── configs/                         # Dataset configs
│   │       ├── __init__.py
│   │       ├── bgl_config.py                # BGL dataset
│   │       ├── hdfs_config.py               # HDFS dataset
│   │       └── custom_config.py             # Custom datasets
│   │
│   ├── information_extraction/              # 🔍 Processing Layer
│   │   ├── __init__.py
│   │   ├── log_parser.py                    # Drain parser
│   │   ├── feature_extractor.py             # Feature extraction
│   │   ├── log_vectorizer.py                # Text vectorization
│   │   ├── categorical_encoder.py           # Categorical encoding
│   │   │
│   │   └── parsers/                         # Format-specific
│   │       ├── __init__.py
│   │       ├── regex_parser.py
│   │       ├── json_parser.py
│   │       └── csv_parser.py
│   │
│   ├── preprocess/                          # 🧹 Preprocessing Layer
│   │   ├── __init__.py
│   │   ├── preprocessor.py                  # Text cleaning
│   │   │
│   │   └── parsers/                         # Format parsers
│   │       ├── __init__.py
│   │       ├── log_parser.py
│   │       ├── event_parser.py
│   │       └── structured_parser.py
│   │
│   ├── applications/                        # 🚀 Application Layer
│   │   ├── __init__.py
│   │   ├── application_interfaces.py        # Config classes
│   │   ├── log_clustering.py                # Clustering app
│   │   ├── log_pattern.py                   # Pattern app
│   │   ├── log_anomaly_detection.py         # Anomaly app
│   │   └── auto_log_summarization.py        # Summarization app
│   │
│   ├── analysis/                            # 📊 Analysis Layer
│   │   ├── __init__.py
│   │   ├── clustering.py                    # Clustering analysis
│   │   ├── anomaly_detection.py             # Anomaly analysis
│   │   └── pattern_analysis.py              # Pattern analysis
│   │
│   ├── algorithms/                          # 🧠 Algorithm Layer
│   │   ├── __init__.py
│   │   │
│   │   ├── clustering_algo/                 # Clustering algorithms
│   │   │   ├── __init__.py
│   │   │   ├── kmeans.py                    # KMeans implementation
│   │   │   ├── dbscan.py                    # DBSCAN implementation
│   │   │   ├── birch.py                     # BIRCH implementation
│   │   │   └── base.py                      # Base algorithm class
│   │   │
│   │   └── anomaly_algo/                    # Anomaly algorithms
│   │       ├── __init__.py
│   │       ├── isolation_forest.py          # Isolation Forest
│   │       ├── local_outlier_factor.py      # LOF
│   │       └── statistical.py               # Statistical methods
│   │
│   └── utils/                               # 🛠️ Utility Layer
│       ├── __init__.py
│       ├── constants.py                     # Global constants
│       ├── functions.py                     # Helper functions
│       ├── config_interfaces.py             # Config classes
│       ├── logger.py                        # Logging setup
│       └── validators.py                    # Input validators
│
├── tests/                                   # ✅ Test Suite
│   ├── __init__.py
│   ├── test_dataloader.py
│   ├── test_parser.py
│   ├── test_clustering.py
│   ├── test_callbacks.py
│   └── fixtures/                            # Test data
│       └── sample_logs.csv
│
├── logs/                                    # 📋 Sample Log Files
│   ├── BGL.log
│   ├── BGL_2000.log                         # Smaller subset
│   ├── HDFS.log
│   ├── HDFS_2000.log
│   └── Thunder.log
│
├── setup.py                                 # Package setup
├── requirements.txt                         # Dependencies
├── README.md                                # Project README
├── LICENSE                                  # BSD-3-Clause
├── CHANGELOG.md                             # Version history
└── .gitignore                               # Git ignore rules
```

---

## Module Responsibilities

### GUI Layer (`logai/gui/`)

#### application.py
**Responsibility**: Main Dash application entry point
**Key Classes**:
- `DashApp` - Dash application wrapper

**Key Functions**:
- `create_app()` - Initialize Dash app
- `setup_layout()` - Configure page layout
- `register_callbacks()` - Register all callbacks

**Imports**:
```python
from dash import Dash
from .pages import clustering, pattern, anomaly_detection
from .callbacks import clustering_cb, pattern_cb, anomaly_cb
```

**Usage**:
```python
app = create_app()
if __name__ == '__main__':
    app.run_server(debug=False, port=8050)
```

---

#### file_manager.py
**Responsibility**: Secure file access and path management
**Key Classes**:
- `FileManager` - Central file access point

**Key Methods**:
- `get_files(log_type)` - List files for log type
- `validate_path(filepath)` - Check path safety
- `get_file_size(filepath)` - Get file size

**Design Pattern**: Singleton
**Purpose**: Prevent directory traversal attacks

**Usage**:
```python
from .file_manager import FileManager
file_manager = FileManager()
file_path = os.path.join(file_manager.base_directory, filename)
```

---

#### callbacks/clustering.py
**Responsibility**: Handle clustering UI interactions
**Key Callbacks**:
- `get_clustering_attributes()` - Load attributes on file select
- `click_run()` - Execute clustering
- `select_cluster()` - Handle cluster selection

**Decorator**: `@callback`
**Pattern**: Dash callback with validation

**Key Features**:
- Input validation
- Error modal display
- Progress feedback
- Result updating

---

#### callbacks/pattern.py
**Responsibility**: Handle pattern detection interactions
**Key Callbacks**:
- `get_attributes()` - Load attributes
- `click_run()` - Execute pattern detection
- `show_pattern_details()` - Display pattern info

---

#### callbacks/anomaly_detection.py
**Responsibility**: Handle anomaly detection interactions
**Key Callbacks**:
- `execute_anomaly_detection()` - Run anomaly detection
- `handle_threshold_change()` - Update threshold
- `display_anomalies()` - Show anomaly results

---

#### pages/clustering.py
**Responsibility**: Define clustering UI layout
**Key Functions**:
- `create_clustering_page()` - Build page layout

**Components**:
- File selection dropdown
- Attribute multi-select
- Algorithm selection
- Parameter tables
- Result visualizations

**Returns**: `html.Div` with full layout

---

#### pages/pattern.py
**Responsibility**: Define pattern detection UI layout
**Key Functions**:
- `create_pattern_page()` - Build page layout

**Components**:
- File & attribute selection
- Parsing algorithm config
- Pattern results table
- Time series visualization

---

### Data Loader (`logai/dataloader/`)

#### data_loader.py
**Responsibility**: Base class for all data loaders
**Key Classes**:
- `DataLoader` - Abstract base class

**Key Methods**:
- `load_data()` - Load data (abstract)
- `validate_data()` - Validate loaded data
- `get_config()` - Return configuration

**Pattern**: Abstract base class (ABC)
**Subclasses**: `OpenSetDataLoader`, custom loaders

---

#### openset_data_loader.py
**Responsibility**: Load from predefined datasets
**Key Classes**:
- `OpenSetDataLoader` - Loads BGL, HDFS, etc.

**Key Methods**:
- `load_data()` - Load and return LogRecord
- `_load_file()` - Read file based on type
- `_create_logrecord()` - Create LogRecord structure

**Supported Datasets**:
- BGL (Blue Gene/L)
- HDFS (Hadoop Distributed File System)
- Thunder (Application logs)
- Custom (CSV, JSON, TSV)

**Data Structure**:
```python
LogRecord(
    body=pd.DataFrame({'logline': [...]}),
    attributes=pd.DataFrame({...}),
    timestamps=pd.Series([...])
)
```

---

#### data_record.py
**Responsibility**: Define data structures
**Key Classes**:
- `LogRecord` - Central data structure

**Fields**:
```python
@dataclass
class LogRecord:
    body: pd.DataFrame           # Log messages
    attributes: pd.DataFrame     # Categorical data
    timestamps: pd.Series        # Event times
    raw: Optional[Dict] = None  # Original data
```

---

### Information Extraction (`logai/information_extraction/`)

#### log_parser.py
**Responsibility**: Parse logs into structured events
**Key Classes**:
- `LogParser` - Log parsing engine

**Algorithms**:
- **Drain**: Template-based parsing
- **Regex**: Pattern-based parsing
- **Custom**: User-defined patterns

**Key Methods**:
- `fit(loglines)` - Learn templates
- `parse(loglines)` - Parse new logs
- `fit_predict(loglines)` - Fit and parse

**Output**:
```python
{
    'template_id': [1, 1, 2, 3, ...],
    'template': ['Error <*>', 'Warning <*>', ...],
    'parsed_tokens': [[...], [...], ...]
}
```

---

#### feature_extractor.py
**Responsibility**: Extract features for grouping
**Key Classes**:
- `FeatureExtractor` - Feature extraction

**Key Methods**:
- `extract()` - Extract features
- `group_by_time()` - Group by timestamp window
- `group_by_category()` - Group by attribute

**Output**: Grouped LogRecord

---

#### log_vectorizer.py
**Responsibility**: Convert logs to vectors
**Key Classes**:
- `LogVectorizer` - Vectorization engine

**Algorithms**:
- **TF-IDF**: Term frequency-inverse document frequency
- **Word2Vec**: Neural word embeddings

**Key Methods**:
- `fit(templates)` - Learn vectorizer
- `transform(templates)` - Vectorize logs
- `fit_transform()` - Fit and transform

**Output**: NumPy array of shape (n_logs, n_features)

---

#### categorical_encoder.py
**Responsibility**: Encode categorical attributes
**Key Classes**:
- `CategoricalEncoder` - Encoding engine

**Methods**:
- **LabelEncoder**: Assign numeric labels
- **OneHotEncoder**: Create binary features

**Key Methods**:
- `fit(attributes)` - Learn encoding
- `transform(attributes)` - Encode attributes
- `fit_transform()` - Fit and transform

**Output**: Numeric array of attributes

---

### Preprocessing (`logai/preprocess/`)

#### preprocessor.py
**Responsibility**: Clean and normalize text
**Key Classes**:
- `Preprocessor` - Text preprocessing

**Operations**:
- Remove special characters
- Lowercase text
- Remove stopwords
- Tokenization

**Key Methods**:
- `clean()` - Clean log lines
- `normalize()` - Normalize text
- `tokenize()` - Split into tokens

---

### Applications (`logai/applications/`)

#### application_interfaces.py
**Responsibility**: Define configuration classes
**Key Classes**:
```python
@dataclass
class WorkFlowConfig:
    open_set_data_loader_config: OpenSetDataLoaderConfig
    preprocessor_config: PreprocessorConfig
    feature_extractor_config: FeatureExtractorConfig
    log_parser_config: LogParserConfig
    log_vectorizer_config: VectorizerConfig
    categorical_encoder_config: CategoricalEncoderConfig
    clustering_config: ClusteringConfig
```

**Purpose**: Type-safe configuration management

---

#### log_clustering.py
**Responsibility**: Orchestrate clustering pipeline
**Key Classes**:
- `LogClustering` - Clustering application

**Key Methods**:
- `execute()` - Run full pipeline
- `get_clusters()` - Return cluster assignments
- `get_attributes()` - Return attributes
- `get_logline_with_clusters()` - Combined results

**Pipeline**:
```
Load Data → Preprocess → Parse → Vectorize → Encode → Cluster
```

---

#### log_pattern.py
**Responsibility**: Pattern detection
**Key Classes**:
- `LogPattern` - Pattern detection application

**Key Methods**:
- `execute()` - Detect patterns
- `get_patterns()` - Return found patterns
- `get_statistics()` - Return statistics

---

#### log_anomaly_detection.py
**Responsibility**: Anomaly detection
**Key Classes**:
- `LogAnomalyDetection` - Anomaly application

**Key Methods**:
- `execute()` - Detect anomalies
- `get_anomalies()` - Return anomalies
- `get_scores()` - Return anomaly scores

---

### Analysis (`logai/analysis/`)

#### clustering.py
**Responsibility**: Clustering analysis and algorithms
**Key Classes**:
- `Clustering` - Clustering engine

**Algorithms**:
- KMeans
- DBSCAN
- BIRCH

**Key Methods**:
- `predict(features)` - Assign clusters
- `get_centers()` - Return cluster centers
- `get_statistics()` - Return cluster stats

---

#### anomaly_detection.py
**Responsibility**: Anomaly analysis
**Key Classes**:
- `AnomalyDetection` - Anomaly engine

**Methods**:
- `predict(features)` - Find anomalies
- `get_scores()` - Return anomaly scores

---

### Algorithms (`logai/algorithms/`)

#### clustering_algo/kmeans.py
**Responsibility**: KMeans clustering
**Key Classes**:
- `KMeans` - KMeans implementation

**Parameters**:
```python
@dataclass
class KMeansParams:
    n_clusters: int = 10
    init: str = 'k-means++'
    max_iter: int = 100
    random_state: int = 42
```

---

#### clustering_algo/dbscan.py
**Responsibility**: DBSCAN clustering
**Key Classes**:
- `DBSCAN` - DBSCAN implementation

**Parameters**:
```python
@dataclass
class DBSCANParams:
    eps: float = 0.5
    min_samples: int = 5
```

---

#### clustering_algo/birch.py
**Responsibility**: BIRCH clustering
**Key Classes**:
- `BIRCH` - BIRCH implementation

**Parameters**:
```python
@dataclass
class BIRCHParams:
    n_clusters: int = 10
    threshold: float = 1.5
```

---

### Utilities (`logai/utils/`)

#### constants.py
**Responsibility**: Define global constants
**Key Constants**:
```python
# Column names
LOG_LOGLINES = 'logline'
LOG_TIMESTAMPS = 'timestamp'
LOG_ATTRIBUTES = 'attributes'

# Default values
DEFAULT_N_CLUSTERS = 10
DEFAULT_SIMILARITY_THRESHOLD = 0.4

# Supported algorithms
VALID_CLUSTERING_ALGORITHMS = ['kmeans', 'dbscan', 'birch']
VALID_VECTORIZERS = ['tfidf', 'word2vec']
```

---

#### functions.py
**Responsibility**: Helper functions
**Key Functions**:
```python
def pad_vectors(vectors, target_length):
    """Pad vectors to target length"""

def normalize_vector(vector):
    """Normalize vector to unit length"""

def calculate_similarity(vec1, vec2):
    """Calculate cosine similarity"""
```

---

#### config_interfaces.py
**Responsibility**: Configuration dataclasses
**Key Classes**:
```python
@dataclass
class OpenSetDataLoaderConfig:
    filepath: str
    dataset_name: str

@dataclass
class LogParserConfig:
    parsing_algorithm: str
    parsing_algo_params: Dict

@dataclass
class ClusteringConfig:
    algo_name: str
    algo_params: Dict
```

---

## Import Patterns

### Correct Import Style

```python
# ✅ CORRECT - Absolute imports from package root
from logai.dataloader.openset_data_loader import OpenSetDataLoader
from logai.applications.application_interfaces import WorkFlowConfig
from logai.utils.constants import LOG_TIMESTAMPS

# ✅ CORRECT - Relative imports within package
from ..dataloader.openset_data_loader import OpenSetDataLoader
from ..applications.application_interfaces import WorkFlowConfig

# ✅ CORRECT - Import specific items
from logai.gui.file_manager import FileManager
from logai.analysis.clustering import Clustering
```

### Import Order

```python
# 1. Standard library
import os
import sys
from typing import List, Dict, Optional
from dataclasses import dataclass

# 2. Third-party libraries
import pandas as pd
import numpy as np
from dash import callback, Input, Output, State
import plotly.express as px

# 3. Local imports
from logai.dataloader.openset_data_loader import OpenSetDataLoader
from logai.applications.application_interfaces import WorkFlowConfig
from logai.utils.constants import LOG_TIMESTAMPS
```

---

## Module Dependencies Graph

```
GUI Layer (application.py)
    ├─ callbacks/ (clustering.py, pattern.py, anomaly_detection.py)
    ├─ pages/ (clustering.py, pattern.py, anomaly_detection.py)
    ├─ demo/ (log_clustering.py, log_pattern.py, log_anomaly.py)
    └─ file_manager.py
         │
         ▼
Applications (log_clustering.py, log_pattern.py)
    │
    ├─ application_interfaces.py (WorkFlowConfig)
    │
    ├─ dataloader/openset_data_loader.py
    │   └─ data_loader.py (base class)
    │
    ├─ preprocess/preprocessor.py
    │
    ├─ information_extraction/
    │   ├─ log_parser.py
    │   ├─ log_vectorizer.py
    │   ├─ categorical_encoder.py
    │   └─ feature_extractor.py
    │
    ├─ analysis/clustering.py
    │   └─ algorithms/clustering_algo/
    │       ├─ kmeans.py
    │       ├─ dbscan.py
    │       └─ birch.py
    │
    └─ utils/
        ├─ constants.py
        ├─ functions.py
        └─ config_interfaces.py
```

---

## Adding New Modules

### Step 1: Create Directory
```bash
mkdir -p logai/newmodule
touch logai/newmodule/__init__.py
```

### Step 2: Create Module File
```python
# logai/newmodule/my_class.py

from typing import Optional
from dataclasses import dataclass

@dataclass
class MyConfig:
    """Configuration for my module"""
    param1: str
    param2: int = 10

class MyClass:
    """Main class for my module"""
    
    def __init__(self, config: MyConfig):
        self.config = config
    
    def process(self, data):
        """Process data"""
        return result
```

### Step 3: Export in __init__.py
```python
# logai/newmodule/__init__.py

from .my_class import MyClass, MyConfig

__all__ = ['MyClass', 'MyConfig']
```

### Step 4: Import in Parent
```python
# logai/__init__.py or logai/applications/

from ..newmodule import MyClass, MyConfig
```

---

## File Organization Best Practices

1. **One class per file** (mostly)
   - Exception: Small related classes

2. **Meaningful names**
   - File name matches class name
   - `log_parser.py` contains `LogParser`

3. **Public modules in __init__.py**
   - Export public APIs
   - Hide implementation details

4. **Group related classes**
   - Algorithms in `algorithms/`
   - Config classes in `utils/`
   - Callbacks in `callbacks/`

5. **Clear dependencies**
   - Avoid circular imports
   - Import only what you need

---

**See also**: [System Architecture](03-SYSTEM-ARCHITECTURE.md) for layer descriptions
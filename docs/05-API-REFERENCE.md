# API Reference

Complete reference for all public classes, methods, and functions in LogAI.

## Table of Contents

1. [Core Applications](#core-applications)
2. [Data Loading](#data-loading)
3. [Data Structures](#data-structures)
4. [Callbacks](#callbacks)
5. [Utilities](#utilities)
6. [Configuration Classes](#configuration-classes)

---

## Core Applications

### LogClustering

**Module**: `logai.applications.log_clustering` (wrapped in `logai.gui.demo.log_clustering`)

**Responsibility**: Orchestrate the clustering pipeline and provide clustering results.

#### Class Definition

```python
class LogClustering:
    """
    Main clustering application.
    
    Orchestrates the entire clustering pipeline:
    1. Load data
    2. Preprocess
    3. Parse logs
    4. Vectorize
    5. Encode attributes
    6. Cluster
    
    Attributes:
        config (WorkFlowConfig): Configuration for all pipeline steps
        _loglines (pd.DataFrame): Raw log lines
        _timestamps (pd.Series): Event timestamps
        _attributes (pd.DataFrame): Categorical attributes
        _clusters (pd.Series): Cluster assignments
    """
    
    def __init__(self, config: WorkFlowConfig = None):
        """
        Initialize LogClustering.
        
        Args:
            config (WorkFlowConfig, optional): Clustering configuration.
                If None, uses default configuration.
                
        Raises:
            ValueError: If config is invalid
        """
        
    def execute_clustering(self, config: WorkFlowConfig) -> None:
        """
        Execute the complete clustering pipeline.
        
        Steps:
            1. Load data using OpenSetDataLoader
            2. Preprocess using Preprocessor
            3. Parse using LogParser (Drain)
            4. Vectorize using LogVectorizer
            5. Encode attributes using CategoricalEncoder
            6. Cluster using Clustering algorithm
            7. Store results in instance variables
        
        Args:
            config (WorkFlowConfig): Complete configuration object
            
        Returns:
            None (results stored in instance variables)
            
        Raises:
            FileNotFoundError: If log file not found
            ValueError: If configuration invalid
            Exception: If processing fails
            
        Example:
            >>> config = WorkFlowConfig(...)
            >>> clustering = LogClustering()
            >>> clustering.execute_clustering(config)
            >>> clusters = clustering.clusters
        """
        
    @property
    def clusters(self) -> pd.Series:
        """
        Get cluster assignments.
        
        Returns:
            pd.Series: Cluster ID for each log line
                Index: log line number (0-based)
                Values: cluster ID (0, 1, 2, ...)
                
        Example:
            >>> clusters = clustering.clusters
            >>> print(clusters.value_counts())
            0    5000
            1    3000
            2    2000
        """
        
    @property
    def loglines(self) -> pd.DataFrame:
        """
        Get log lines with templates.
        
        Returns:
            pd.DataFrame: Columns: logline, template_id
                logline: Original log message
                template_id: Assigned template ID
                
        Example:
            >>> loglines = clustering.loglines
            >>> print(loglines.head())
        """
        
    @property
    def attributes(self) -> pd.DataFrame:
        """
        Get categorical attributes.
        
        Returns:
            pd.DataFrame: Categorical columns from logs
            
        Example:
            >>> attrs = clustering.attributes
            >>> print(attrs.columns)
        """
        
    @property
    def timestamps(self) -> pd.Series:
        """
        Get event timestamps.
        
        Returns:
            pd.Series: Datetime for each log
            
        Example:
            >>> times = clustering.timestamps
        """
        
    @property
    def logline_with_clusters(self) -> pd.DataFrame:
        """
        Get combined results: logs, clusters, attributes, timestamps.
        
        Returns:
            pd.DataFrame: Combined data
                Columns: logline, cluster_id, attributes..., timestamp
                
        Example:
            >>> results = clustering.logline_with_clusters
            >>> results.to_csv('clustering_results.csv')
        """
        
    def get_cluster_summary(self) -> Dict[int, Dict]:
        """
        Get summary statistics for each cluster.
        
        Returns:
            Dict: {cluster_id: {'size': int, 'percentage': float, 'templates': [...], ...}}
                cluster_id: Cluster identifier
                size: Number of logs in cluster
                percentage: % of total logs
                templates: List of template IDs in cluster
                
        Example:
            >>> summary = clustering.get_cluster_summary()
            >>> print(f"Cluster 0: {summary[0]['size']} logs")
        """
        
    def get_cluster_details(self, cluster_id: int) -> pd.DataFrame:
        """
        Get all logs in a specific cluster.
        
        Args:
            cluster_id (int): Cluster ID to retrieve
            
        Returns:
            pd.DataFrame: Logs in cluster with all attributes
            
        Raises:
            ValueError: If cluster_id doesn't exist
            
        Example:
            >>> cluster_0_logs = clustering.get_cluster_details(0)
            >>> print(f"Cluster 0 has {len(cluster_0_logs)} logs")
        """
        
    def get_attributes(self) -> pd.DataFrame:
        """
        Get available attributes (columns).
        
        Returns:
            pd.DataFrame: Attribute names and sample values
            
        Example:
            >>> attrs = clustering.get_attributes()
            >>> print(list(attrs.columns))
        """
```

#### Usage Example

```python
from logai.gui.demo.log_clustering import Clustering
from logai.applications.application_interfaces import WorkFlowConfig
from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig
from logai.information_extraction.log_parser import LogParserConfig
from logai.analysis.clustering import ClusteringConfig

# 1. Create configuration
config = WorkFlowConfig(
    open_set_data_loader_config=OpenSetDataLoaderConfig(
        filepath='/path/to/BGL.log',
        dataset_name='BGL'
    ),
    log_parser_config=LogParserConfig(
        parsing_algorithm='drain',
        parsing_algo_params={'sim_th': 0.4, 'depth': 4}
    ),
    clustering_config=ClusteringConfig(
        algo_name='kmeans',
        algo_params={'n_clusters': 10}
    )
)

# 2. Create and execute clustering
clustering = Clustering()
clustering.execute_clustering(config)

# 3. Access results
clusters = clustering.clusters
loglines = clustering.loglines
attributes = clustering.attributes

# 4. Get cluster details
cluster_0 = clustering.get_cluster_details(0)
summary = clustering.get_cluster_summary()

# 5. Export results
results_df = clustering.logline_with_clusters
results_df.to_csv('clustering_results.csv', index=False)
```

---

### LogPattern

**Module**: `logai.applications.log_pattern` (wrapped in `logai.gui.demo.log_pattern`)

**Responsibility**: Detect and analyze log patterns.

#### Class Definition

```python
class LogPattern:
    """
    Log pattern detection application.
    
    Finds recurring patterns in log data.
    """
    
    def execute_pattern_detection(self, config: WorkFlowConfig) -> None:
        """
        Execute pattern detection pipeline.
        
        Args:
            config (WorkFlowConfig): Configuration with parser settings
            
        Raises:
            ValueError: If configuration invalid
        """
        
    @property
    def patterns(self) -> pd.DataFrame:
        """
        Get detected patterns.
        
        Returns:
            pd.DataFrame: Columns: template, count, percentage, examples
        """
        
    def get_pattern_details(self, template_id: int) -> pd.DataFrame:
        """
        Get logs matching a specific pattern.
        
        Args:
            template_id (int): Pattern/template ID
            
        Returns:
            pd.DataFrame: Logs matching pattern
        """
```

---

### LogAnomaly

**Module**: `logai.applications.log_anomaly_detection`

**Responsibility**: Detect anomalies in log data.

#### Class Definition

```python
class LogAnomaly:
    """
    Log anomaly detection application.
    
    Identifies anomalous logs.
    """
    
    def execute_anomaly_detection(self, config: WorkFlowConfig) -> None:
        """
        Execute anomaly detection pipeline.
        
        Args:
            config (WorkFlowConfig): Configuration
        """
        
    @property
    def anomalies(self) -> pd.Series:
        """
        Get anomaly flags.
        
        Returns:
            pd.Series: Boolean, True if anomaly
        """
        
    @property
    def anomaly_scores(self) -> pd.Series:
        """
        Get anomaly scores.
        
        Returns:
            pd.Series: Float (0-1), higher = more anomalous
        """
```

---

## Data Loading

### OpenSetDataLoader

**Module**: `logai.dataloader.openset_data_loader`

**Responsibility**: Load logs from standard datasets.

#### Class Definition

```python
class OpenSetDataLoader:
    """
    Load logs from predefined open-source datasets.
    
    Supports: BGL, HDFS, Thunder, and custom formats.
    """
    
    def __init__(self, config: OpenSetDataLoaderConfig):
        """
        Initialize loader with configuration.
        
        Args:
            config (OpenSetDataLoaderConfig): Configuration
                filepath: Path to log file
                dataset_name: 'BGL', 'HDFS', 'Thunder', or 'Custom'
                
        Raises:
            ValueError: If dataset_name not supported
            FileNotFoundError: If file not found
        """
        
    def load_data(self) -> LogRecord:
        """
        Load and parse log data.
        
        Returns:
            LogRecord: Contains:
                body: DataFrame with 'logline' column
                attributes: DataFrame with categorical columns
                timestamps: Series with event times
                
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format invalid
            
        Example:
            >>> loader = OpenSetDataLoader(config)
            >>> logrecord = loader.load_data()
            >>> print(logrecord.body.shape)
            (10000, 1)
        """
        
    @property
    def dl_config(self):
        """
        Get dataset configuration.
        
        Returns:
            DatasetConfig: Dataset-specific settings
        """
```

#### Configuration Example

```python
config = OpenSetDataLoaderConfig(
    filepath='/data/logs/BGL.log',
    dataset_name='BGL'
)

loader = OpenSetDataLoader(config)
logrecord = loader.load_data()

# Access data
print(f"Logs: {logrecord.body.shape[0]}")
print(f"Attributes: {list(logrecord.attributes.columns)}")
print(f"Timestamps: {logrecord.timestamps.min()} to {logrecord.timestamps.max()}")
```

---

### DataLoader (Base Class)

**Module**: `logai.dataloader.data_loader`

**Responsibility**: Base class for custom data loaders.

#### Class Definition

```python
class DataLoader:
    """
    Abstract base class for data loaders.
    
    Subclass for custom data sources.
    """
    
    @abstractmethod
    def load_data(self) -> LogRecord:
        """
        Load data from source.
        
        Returns:
            LogRecord: Loaded data
        """
```

---

## Data Structures

### LogRecord

**Module**: `logai.dataloader.data_record`

**Responsibility**: Container for loaded log data.

#### Class Definition

```python
@dataclass
class LogRecord:
    """
    Container for log data.
    
    Represents loaded logs with structure.
    """
    
    body: pd.DataFrame
        """
        DataFrame with log content.
        
        Columns:
            logline: str - The log message
            template_id: int (optional) - Assigned template after parsing
        """
    
    attributes: pd.DataFrame = None
        """
        Categorical attributes for logs.
        
        Example columns: Code1, Code2, Component
        One row per log (same length as body)
        """
    
    timestamps: pd.Series = None
        """
        Event timestamps for logs.
        
        Type: datetime64
        One timestamp per log (same length as body)
        """
    
    raw: Dict = None
        """
        Raw data from source (optional).
        
        May contain format-specific data.
        """

    def __len__(self) -> int:
        """Return number of logs."""
        return len(self.body)
    
    def get_logline(self, index: int) -> str:
        """Get log line by index."""
        return self.body.iloc[index]['logline']
    
    def get_attribute(self, index: int, attr_name: str):
        """Get attribute value for log."""
        return self.attributes.iloc[index][attr_name]
```

#### Usage Example

```python
# Create LogRecord
logrecord = LogRecord(
    body=pd.DataFrame({'logline': ['error occurred', 'warning issued']}),
    attributes=pd.DataFrame({'Code': ['C1', 'C2']}),
    timestamps=pd.Series([datetime.now(), datetime.now()])
)

# Access data
print(f"Total logs: {len(logrecord)}")
print(f"First log: {logrecord.get_logline(0)}")
print(f"First attribute: {logrecord.get_attribute(0, 'Code')}")
```

---

## Callbacks

### Clustering Callbacks

**Module**: `logai.gui.callbacks.clustering`

#### Functions

```python
@callback(
    Output("attribute-name-options", "options"),
    Output("attribute-name-options", "value"),
    [
        Input("log-type-select", "value"),
        Input("file-select", "value"),
    ],
    allow_duplicate=True,
)
def get_clustering_attributes(
    log_type: str,
    selected_file: str
) -> Tuple[List[Dict], List[str]]:
    """
    Load attributes when file selected.
    
    Triggered when user selects a log file.
    Returns available attributes for the file.
    
    Args:
        log_type (str): Selected log type (BGL, HDFS, Custom, etc.)
        selected_file (str): Selected filename
        
    Returns:
        Tuple[options, values]:
            options: List of {'label': name, 'value': name}
            values: List of selected attribute names
            
    Raises:
        ValueError: If file format invalid
        FileNotFoundError: If file not found
    """
```

```python
@callback(
    Output("clustering-attribute-options", "children"),
    Output("clustering_exception_modal", "is_open"),
    Output("clustering_exception_modal_content", "children"),
    [
        Input("clustering-btn", "n_clicks"),
        Input("clustering_exception_modal_close", "n_clicks"),
    ],
    [
        State("log-type-select", "value"),
        State("attribute-name-options", "value"),
        State("file-select", "value"),
        State("parsing-algo-select", "value"),
        State("parsing-param-table", "children"),
        State("vectorization-algo-select", "value"),
        State("categorical-encoder-select", "value"),
        State("clustering-algo-select", "value"),
        State("clustering-param-table", "children"),
    ],
)
def click_run(
    btn_click: int,
    modal_close: int,
    log_type: str,
    attributes: List[str],
    filename: str,
    parsing_algo: str,
    parsing_params: List[Dict],
    vectorization_algo: str,
    categorical_encoder: str,
    clustering_algo: str,
    clustering_params: List[Dict]
) -> Tuple[html.Div, bool, str]:
    """
    Execute clustering pipeline.
    
    Triggered when user clicks "Run Clustering" button.
    
    Args:
        btn_click (int): Clustering button click count
        modal_close (int): Modal close button click count
        log_type (str): Selected log type
        attributes (List[str]): Selected attributes
        filename (str): Selected log file
        parsing_algo (str): Parsing algorithm (drain, regex, etc.)
        parsing_params (List[Dict]): Parsing parameters
        vectorization_algo (str): Vectorization algorithm
        categorical_encoder (str): Encoding algorithm
        clustering_algo (str): Clustering algorithm (kmeans, dbscan, birch)
        clustering_params (List[Dict]): Clustering parameters
        
    Returns:
        Tuple[content, modal_open, error_msg]:
            content: Result content to display
            modal_open: Whether to show error modal
            error_msg: Error message if failed
    """
```

### Pattern Callbacks

**Module**: `logai.gui.callbacks.pattern`

```python
@callback(...)
def get_attributes(
    log_type: str,
    selected_file: str
) -> Tuple[List[Dict], List[str]]:
    """
    Load attributes for pattern detection.
    
    Similar to clustering attributes callback.
    """
```

```python
@callback(...)
def click_run(
    btn_click: int,
    modal_close: int,
    # ... other parameters
) -> Tuple[html.Div, bool, str]:
    """
    Execute pattern detection pipeline.
    
    Similar to clustering execution callback.
    """
```

---

## Utilities

### Constants

**Module**: `logai.utils.constants`

```python
# Log column names
LOG_TIMESTAMPS = "timestamp"
LOG_ATTRIBUTES = "attributes"
LOG_BODY = "body"

# Default values
DEFAULT_SAMPLE_SIZE = 1000
DEFAULT_N_CLUSTERS = 10
DEFAULT_THRESHOLD = 0.5

# Algorithm names
ALGORITHM_KMEANS = "kmeans"
ALGORITHM_DBSCAN = "dbscan"
ALGORITHM_BIRCH = "birch"

ALGORITHM_DRAIN = "drain"
ALGORITHM_REGEX = "regex"

ALGORITHM_TFIDF = "tfidf"
ALGORITHM_WORD2VEC = "word2vec"
```

### Helper Functions

**Module**: `logai.utils.functions`

```python
def pad_sequences(
    sequences: List[List[float]],
    maxlen: int = None,
    padding: str = 'post',
    value: float = 0.0
) -> np.ndarray:
    """
    Pad sequences to same length.
    
    Args:
        sequences (List[List[float]]): Sequences to pad
        maxlen (int, optional): Target length. If None, use max sequence length.
        padding (str): 'pre' or 'post' - pad at beginning or end
        value (float): Padding value (usually 0)
        
    Returns:
        np.ndarray: Padded sequences (n_samples, maxlen)
        
    Example:
        >>> seqs = [[1, 2, 3], [4, 5], [6]]
        >>> padded = pad_sequences(seqs)
        >>> print(padded.shape)
        (3, 3)
    """
```

```python
def normalize_vector(
    vector: np.ndarray,
    norm: str = 'l2'
) -> np.ndarray:
    """
    Normalize vector.
    
    Args:
        vector (np.ndarray): Vector to normalize
        norm (str): 'l1', 'l2' - normalization type
        
    Returns:
        np.ndarray: Normalized vector
    """
```

```python
def get_sample_data(
    dataset_name: str,
    sample_size: int = 1000
) -> LogRecord:
    """
    Get sample data for testing.
    
    Args:
        dataset_name (str): 'BGL', 'HDFS', etc.
        sample_size (int): Number of logs to sample
        
    Returns:
        LogRecord: Sample data
    """
```

---

## Configuration Classes

### WorkFlowConfig

**Module**: `logai.applications.application_interfaces`

```python
@dataclass
class WorkFlowConfig:
    """
    Master configuration for entire workflow.
    
    Contains configurations for all pipeline stages.
    """
    
    open_set_data_loader_config: OpenSetDataLoaderConfig = None
        """Configuration for data loading"""
    
    data_loader_config: DataLoaderConfig = None
        """Configuration for custom data loader"""
    
    preprocessor_config: PreprocessorConfig = None
        """Configuration for text preprocessing"""
    
    feature_extractor_config: FeatureExtractorConfig = None
        """Configuration for feature extraction"""
    
    log_parser_config: LogParserConfig = None
        """Configuration for log parsing (Drain)"""
    
    log_vectorizer_config: VectorizerConfig = None
        """Configuration for log vectorization"""
    
    categorical_encoder_config: CategoricalEncoderConfig = None
        """Configuration for categorical encoding"""
    
    clustering_config: ClusteringConfig = None
        """Configuration for clustering algorithm"""

    @classmethod
    def from_dict(cls, config_dict: Dict) -> 'WorkFlowConfig':
        """
        Create WorkFlowConfig from dictionary.
        
        Args:
            config_dict (Dict): Configuration dictionary
            
        Returns:
            WorkFlowConfig: Configuration object
            
        Example:
            >>> config_dict = {
            ...     'open_set_data_loader_config': {...},
            ...     'log_parser_config': {...},
            ... }
            >>> config = WorkFlowConfig.from_dict(config_dict)
        """
    
    def to_dict(self) -> Dict:
        """
        Convert to dictionary.
        
        Returns:
            Dict: Configuration as dictionary
        """
```

### OpenSetDataLoaderConfig

**Module**: `logai.dataloader.openset_data_loader`

```python
@dataclass
class OpenSetDataLoaderConfig:
    """Configuration for OpenSetDataLoader."""
    
    filepath: str
        """Path to log file"""
    
    dataset_name: str
        """Dataset name: 'BGL', 'HDFS', 'Thunder', 'Custom'"""
    
    custom_delimiter_regex: Optional[str] = None
        """Custom regex for parsing (for 'Custom' dataset)"""
    
    sample_size: Optional[int] = None
        """Sample size (None = use all logs)"""

    def __post_init__(self):
        """Validate configuration."""
        if self.dataset_name not in ['BGL', 'HDFS', 'Thunder', 'Custom']:
            raise ValueError(f"Unknown dataset: {self.dataset_name}")
        
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"File not found: {self.filepath}")
```

### LogParserConfig

**Module**: `logai.information_extraction.log_parser`

```python
@dataclass
class LogParserConfig:
    """Configuration for log parsing."""
    
    parsing_algorithm: str
        """Algorithm: 'drain', 'regex', etc."""
    
    parsing_algo_params: Dict = None
        """Algorithm-specific parameters"""

    def __post_init__(self):
        if self.parsing_algorithm not in ['drain', 'regex']:
            raise ValueError(f"Unknown algorithm: {self.parsing_algorithm}")

# For Drain algorithm
@dataclass
class DrainParams:
    """Parameters for Drain algorithm."""
    
    sim_th: float = 0.4
        """Similarity threshold (0-1)"""
    
    depth: int = 4
        """Tree depth for template matching"""
    
    max_children: int = 100
        """Max children per tree node"""
```

### ClusteringConfig

**Module**: `logai.analysis.clustering`

```python
@dataclass
class ClusteringConfig:
    """Configuration for clustering."""
    
    algo_name: str
        """Algorithm: 'kmeans', 'dbscan', 'birch'"""
    
    algo_params: Dict = None
        """Algorithm-specific parameters"""

# For KMeans
@dataclass
class KMeansParams:
    n_clusters: int = 10
        """Number of clusters"""
    
    random_state: int = 42
        """Random seed for reproducibility"""
    
    max_iter: int = 300
        """Maximum iterations"""

# For DBSCAN
@dataclass
class DBSCANParams:
    eps: float = 0.5
        """Epsilon neighborhood radius"""
    
    min_samples: int = 5
        """Minimum samples in neighborhood"""

# For BIRCH
@dataclass
class BIRCHParams:
    n_clusters: int = 10
        """Number of clusters"""
    
    threshold: float = 0.5
        """Distance threshold"""
```

---

## Common Patterns

### Loading and Clustering Data

```python
from logai.gui.demo.log_clustering import Clustering
from logai.applications.application_interfaces import WorkFlowConfig
from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig
from logai.information_extraction.log_parser import LogParserConfig, DrainParams
from logai.analysis.clustering import ClusteringConfig, KMeansParams

# 1. Configure
config = WorkFlowConfig(
    open_set_data_loader_config=OpenSetDataLoaderConfig(
        filepath='/data/BGL.log',
        dataset_name='BGL'
    ),
    log_parser_config=LogParserConfig(
        parsing_algorithm='drain',
        parsing_algo_params=DrainParams(sim_th=0.4, depth=4)
    ),
    clustering_config=ClusteringConfig(
        algo_name='kmeans',
        algo_params=KMeansParams(n_clusters=10)
    )
)

# 2. Execute
clustering = Clustering()
clustering.execute_clustering(config)

# 3. Analyze
results = clustering.logline_with_clusters
print(results.head())
print(clustering.get_cluster_summary())
```

### Custom Data Loading

```python
from logai.dataloader.data_loader import DataLoader
from logai.dataloader.data_record import LogRecord
import pandas as pd

class CustomDataLoader(DataLoader):
    """Custom loader for your data format."""
    
    def load_data(self) -> LogRecord:
        # Load your data
        df = pd.read_csv('mydata.csv')
        
        # Create LogRecord
        logrecord = LogRecord(
            body=pd.DataFrame({'logline': df['message']}),
            attributes=df[['attribute1', 'attribute2']],
            timestamps=pd.to_datetime(df['timestamp'])
        )
        
        return logrecord
```

### Error Handling in Callbacks

```python
from dash import callback, Input, Output, State
import html

@callback(
    Output("results", "children"),
    Input("button", "n_clicks"),
    State("input", "value"),
)
def process_with_error_handling(n_clicks, input_value):
    """Callback with comprehensive error handling."""
    
    try:
        # Validate input
        if not input_value:
            return html.Div("Please provide input", style={'color': 'red'})
        
        # Process
        config = build_config(input_value)
        clustering = Clustering()
        clustering.execute_clustering(config)
        
        # Return results
        results = clustering.logline_with_clusters
        return html.Div(f"Success! Found {len(results)} logs")
        
    except FileNotFoundError as e:
        return html.Div(f"File not found", style={'color': 'red'})
        
    except ValueError as e:
        return html.Div(f"Invalid configuration: {str(e)}", style={'color': 'red'})
        
    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        print(error_msg)  # Log to console
        return html.Div("An unexpected error occurred", style={'color': 'red'})
```

---

## Quick Reference

### Import Common Classes

```python
# Applications
from logai.gui.demo.log_clustering import Clustering
from logai.gui.demo.log_pattern import LogPattern
from logai.gui.demo.log_anomaly import LogAnomaly

# Data Loading
from logai.dataloader.openset_data_loader import OpenSetDataLoader

# Configurations
from logai.applications.application_interfaces import WorkFlowConfig
from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig
from logai.information_extraction.log_parser import LogParserConfig, DrainParams
from logai.analysis.clustering import ClusteringConfig, KMeansParams

# Data Structures
from logai.dataloader.data_record import LogRecord

# Callbacks
from dash import callback, Input, Output, State

# Utilities
from logai.utils.functions import pad_sequences, normalize_vector
from logai.utils.constants import LOG_TIMESTAMPS, LOG_BODY
```

### Common Operations

```python
# Load data
loader = OpenSetDataLoader(config)
logrecord = loader.load_data()

# Cluster logs
clustering = Clustering()
clustering.execute_clustering(config)
clusters = clustering.clusters

# Get results
results = clustering.logline_with_clusters
summary = clustering.get_cluster_summary()
cluster_0 = clustering.get_cluster_details(0)

# Export
results.to_csv('output.csv')
results.to_json('output.json')
```

---

## Deprecations

**Note**: Some classes have been reorganized. Old imports still work but new code should use:

```python
# OLD (still works)
from logai.applications.log_clustering import LogClustering

# NEW (preferred)
from logai.gui.demo.log_clustering import Clustering
```

---

## See Also

- [Data Flows](06-DATA-FLOWS.md) - Detailed data transformations
- [Configuration Guide](08-CONFIGURATION.md) - More configuration examples
- [Callbacks Guide](09-CALLBACKS-GUIDE.md) - Callback patterns and best practices

---

**Last Updated**: December 16, 2025
**API Version**: 1.0.0
# Configuration Guide

Complete guide to configuring LogAI for different use cases and environments.

## Table of Contents

1. [Configuration Overview](#configuration-overview)
2. [Data Loading Configuration](#data-loading-configuration)
3. [Preprocessing Configuration](#preprocessing-configuration)
4. [Log Parsing Configuration](#log-parsing-configuration)
5. [Vectorization Configuration](#vectorization-configuration)
6. [Categorical Encoding Configuration](#categorical-encoding-configuration)
7. [Clustering Configuration](#clustering-configuration)
8. [Anomaly Detection Configuration](#anomaly-detection-configuration)
9. [Complete Workflow Examples](#complete-workflow-examples)
10. [Advanced Configuration](#advanced-configuration)
11. [Environment Variables](#environment-variables)
12. [Configuration Files](#configuration-files)

---

## Configuration Overview

### Configuration Hierarchy

```
┌──────────────────────────────────────────────────────┐
│         WorkFlowConfig (Master Config)               │
│                                                      │
│  Contains all sub-configurations                    │
└──────────────────────────────────────────────────────┘
              │
    ┌─────────┼─────────┬────────────┬──────────────┐
    │         │         │            │              │
    ▼         ▼         ▼            ▼              ▼
┌────────┐┌─────────┐┌──────────┐┌──────────┐┌───────────┐
│OpenSet ││Preproc. ││LogParser ││Vectorizer││Categorical│
│DataLdr ││Config   ││Config    ││Config    ││EncoderConf│
└────────┘└─────────┘└──────────┘└──────────┘└───────────┘
    │         │         │            │              │
    ▼         ▼         ▼            ▼              ▼
Algorithm  Options   Algorithm    Algorithm    Algorithm
Parameters         Parameters    Parameters    Parameters
```

### Configuration Methods

```python
# Method 1: Dictionary (Most Flexible)
config_dict = {
    'open_set_data_loader_config': {
        'filepath': '/data/BGL.log',
        'dataset_name': 'BGL',
        'sample_size': 10000
    },
    'log_parser_config': {
        'parsing_algorithm': 'drain',
        'parsing_algo_params': {
            'sim_th': 0.4,
            'depth': 4
        }
    },
    # ... other configs ...
}
config = WorkFlowConfig.from_dict(config_dict)

# Method 2: YAML File (Most Readable)
# See Configuration Files section

# Method 3: Python Objects (Type-Safe)
config = WorkFlowConfig(
    open_set_data_loader_config=OpenSetDataLoaderConfig(
        filepath='/data/BGL.log',
        dataset_name='BGL'
    ),
    # ... other configs ...
)

# Method 4: Environment Variables
# See Environment Variables section
```

---

## Data Loading Configuration

### OpenSetDataLoaderConfig

```python
from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig

# Basic configuration
config = OpenSetDataLoaderConfig(
    filepath='/path/to/log/file.log',
    dataset_name='BGL',  # or 'HDFS', 'Thunder', 'Custom'
    sample_size=None     # None = use all logs
)
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `filepath` | str | Required | Path to log file |
| `dataset_name` | str | Required | Dataset: BGL, HDFS, Thunder, Custom |
| `custom_delimiter_regex` | str | None | Regex for custom datasets |
| `sample_size` | int | None | Number of logs to load (None = all) |

### Dataset-Specific Configurations

#### BGL Dataset

```python
config = OpenSetDataLoaderConfig(
    filepath='/data/BGL.log',
    dataset_name='BGL',
    sample_size=10000
)

# BGL Format:
# Label,Timestamp,Date,User,Month,Day,Time,Code1,Code2,Component,EventTemplate

# Output LogRecord:
# - body: DataFrame with 'logline' column
# - attributes: DataFrame with [Code1, Code2, Component]
# - timestamps: Series with event times
```

#### HDFS Dataset

```python
config = OpenSetDataLoaderConfig(
    filepath='/data/HDFS.log',
    dataset_name='HDFS',
    sample_size=50000
)

# HDFS Format:
# Timestamp,Date,User,Admin User,IP,Severity,Component,EventTemplate

# Output LogRecord:
# - body: DataFrame with 'logline' column
# - attributes: DataFrame with [Component, Severity]
# - timestamps: Series with event times
```

#### Thunder Dataset

```python
config = OpenSetDataLoaderConfig(
    filepath='/data/Thunder.log',
    dataset_name='Thunder',
    sample_size=5000
)

# Thunder Format:
# Date,Time,Component,Type,Message

# Output LogRecord:
# - body: DataFrame with 'logline' column
# - attributes: DataFrame with [Component, Type]
# - timestamps: Series with event times
```

#### Custom Dataset

```python
config = OpenSetDataLoaderConfig(
    filepath='/data/custom.log',
    dataset_name='Custom',
    custom_delimiter_regex=r'^\[(?P<timestamp>[^\]]+)\]\s+(?P<level>\w+)\s+(?P<message>.+)$',
    sample_size=None
)

# Custom Format: Define your own regex
# Example: [2025-12-16 10:00:00] INFO Processing started
# Regex groups: timestamp, level, message

# The regex should have named groups:
# - timestamp: Required (parsed to datetime)
# - message or logline: Required (log content)
# - Other groups: Become attributes
```

### Loading Examples

```python
from logai.dataloader.openset_data_loader import OpenSetDataLoader

# Example 1: Load BGL with all logs
config = OpenSetDataLoaderConfig(
    filepath='/data/BGL.log',
    dataset_name='BGL'
)
loader = OpenSetDataLoader(config)
logrecord = loader.load_data()
print(f"Loaded {len(logrecord)} logs")

# Example 2: Load HDFS with sampling
config = OpenSetDataLoaderConfig(
    filepath='/data/HDFS.log',
    dataset_name='HDFS',
    sample_size=100000
)
loader = OpenSetDataLoader(config)
logrecord = loader.load_data()

# Example 3: Load custom format
config = OpenSetDataLoaderConfig(
    filepath='/data/app.log',
    dataset_name='Custom',
    custom_delimiter_regex=r'^\[(?P<timestamp>[^\]]+)\]\s+(?P<level>\w+)\s+(?P<service>\w+)\s+(?P<message>.+)$'
)
loader = OpenSetDataLoader(config)
logrecord = loader.load_data()
print(f"Attributes: {list(logrecord.attributes.columns)}")  # ['level', 'service']
```

---

## Preprocessing Configuration

### PreprocessorConfig

```python
from logai.dataloader.data_loader import PreprocessorConfig

config = PreprocessorConfig(
    lowercase=True,
    remove_special_chars=True,
    remove_numbers=False,
    remove_punctuation=True,
    remove_stopwords=False,
    stemming=False,
    lemmatization=False
)
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lowercase` | bool | True | Convert to lowercase |
| `remove_special_chars` | bool | True | Remove special characters |
| `remove_numbers` | bool | False | Remove numeric digits |
| `remove_punctuation` | bool | True | Remove punctuation marks |
| `remove_stopwords` | bool | False | Remove common words (a, the, is) |
| `stemming` | bool | False | Reduce words to root form |
| `lemmatization` | bool | False | Convert to base form using dictionary |

### Preprocessing Examples

#### Example 1: Minimal Preprocessing

```python
config = PreprocessorConfig(
    lowercase=True,
    remove_special_chars=False,
    remove_numbers=False,
    remove_punctuation=False,
    remove_stopwords=False
)

# Input:  "[2025-12-16 10:00:00] ERROR: Connection timeout on 192.168.1.1"
# Output: "[2025-12-16 10:00:00] error: connection timeout on 192.168.1.1"
```

#### Example 2: Aggressive Preprocessing

```python
config = PreprocessorConfig(
    lowercase=True,
    remove_special_chars=True,
    remove_numbers=True,
    remove_punctuation=True,
    remove_stopwords=True,
    stemming=True
)

# Input:  "[2025-12-16 10:00:00] ERROR: Connection timeouts on server"
# Output: "error connect timeout server"
```

#### Example 3: Balanced Preprocessing

```python
config = PreprocessorConfig(
    lowercase=True,
    remove_special_chars=True,
    remove_numbers=False,
    remove_punctuation=True,
    remove_stopwords=False,
    stemming=False,
    lemmatization=False
)

# Input:  "[ERROR] Connection failed on node-005 at 10:00"
# Output: "error connection failed on node 005 at 10 00"
```

### Preprocessing Best Practices

```python
# For Log Analysis: Use Minimal Preprocessing
# ├─ Preserve structure (numbers, special chars)
# ├─ Logs contain meaningful structure
# └─ Numbers (error codes, IPs) are important

# For NLP Tasks: Use Aggressive Preprocessing
# ├─ Remove noise
# ├─ Normalize variations
# └─ Focus on semantic meaning

# For Clustering: Use Moderate Preprocessing
# ├─ Remove noise but keep structure
# ├─ Balance semantics with structure
# └─ Test different levels
```

---

## Log Parsing Configuration

### LogParserConfig

```python
from logai.information_extraction.log_parser import LogParserConfig, DrainParams

config = LogParserConfig(
    parsing_algorithm='drain',
    parsing_algo_params=DrainParams(
        sim_th=0.4,
        depth=4,
        max_children=100
    )
)
```

### Supported Algorithms

#### Drain Algorithm

**Best for**: Most log types, general purpose

```python
from logai.information_extraction.log_parser import DrainParams

# Default configuration
params = DrainParams(
    sim_th=0.4,      # Similarity threshold
    depth=4,         # Tree depth
    max_children=100 # Max children per node
)

config = LogParserConfig(
    parsing_algorithm='drain',
    parsing_algo_params=params
)
```

**Parameters Explained**:

```python
# sim_th: Similarity Threshold (0.0 to 1.0)
# ├─ Lower (0.1-0.2): More aggressive matching
# │  └─ Fewer templates (more generalization)
# ├─ Medium (0.4-0.5): Balanced
# │  └─ Moderate templates (good for most cases)
# └─ Higher (0.7-0.9): Conservative matching
#    └─ More templates (specific patterns)

# depth: Parse Tree Depth
# ├─ Shallow (2-3): Fast, less accurate
# ├─ Medium (4-5): Balanced (recommended)
# └─ Deep (6+): Slow, more accurate

# max_children: Max Child Nodes per Parent
# ├─ Small (10-50): Less memory, faster
# ├─ Medium (100): Balanced (default)
# └─ Large (500+): More memory, better accuracy
```

**Example Configurations**:

```python
# Configuration 1: Fast Parsing (Large Datasets)
config = LogParserConfig(
    parsing_algorithm='drain',
    parsing_algo_params=DrainParams(
        sim_th=0.3,      # More aggressive
        depth=3,         # Shallow tree
        max_children=50
    )
)

# Configuration 2: Balanced (Recommended)
config = LogParserConfig(
    parsing_algorithm='drain',
    parsing_algo_params=DrainParams(
        sim_th=0.4,      # Moderate
        depth=4,         # Medium depth
        max_children=100
    )
)

# Configuration 3: Accurate Parsing
config = LogParserConfig(
    parsing_algorithm='drain',
    parsing_algo_params=DrainParams(
        sim_th=0.6,      # Conservative
        depth=5,         # Deep tree
        max_children=200
    )
)
```

### Parsing Best Practices

```python
# For BGL/HDFS: Use sim_th=0.4-0.5
# ├─ Logs have structured format
# └─ Default parameters work well

# For Custom Logs: Experiment with sim_th
# ├─ Start with 0.4
# ├─ Increase if too many templates
# └─ Decrease if too few templates

# For Large Datasets: Reduce depth & max_children
# ├─ Faster processing
# └─ Slightly less accuracy

# For Accuracy: Increase depth & max_children
# ├─ Slower processing
# └─ Better template extraction
```

---

## Vectorization Configuration

### VectorizerConfig

```python
from logai.feature_extraction.log_vectorizer import VectorizerConfig

config = VectorizerConfig(
    algo_name='tfidf',  # or 'word2vec', 'doc2vec'
    algo_params={
        'vocab_size': 500,
        'max_features': None
    }
)
```

### Supported Algorithms

#### TF-IDF Vectorization

**Best for**: Fast, interpretable, baseline

```python
from logai.feature_extraction.log_vectorizer import TFIDFParams

config = VectorizerConfig(
    algo_name='tfidf',
    algo_params=TFIDFParams(
        vocab_size=500,        # Vocabulary size
        max_features=None,     # Max features (None = all)
        min_df=1,             # Min document frequency
        max_df=1.0,           # Max document frequency
        sublinear_tf=False    # Sublinear term frequency scaling
    )
)

# Output: Dense matrix (n_logs x vocab_size)
# Type: float32
# Memory: ~400MB for 10K logs with vocab_size=500
```

**Parameters**:

```python
# vocab_size: Vocabulary Size
# ├─ Small (100-200): Fast, less information
# ├─ Medium (500): Balanced (default)
# └─ Large (1000+): Slow, more information

# max_features: Max features to keep
# ├─ None: Keep all (no limit)
# └─ int: Limit to top N features

# min_df: Minimum Document Frequency
# ├─ 1 (default): Include all words
# ├─ 5: Include words in ≥5 docs
# └─ 0.01: Include words in ≥1% of docs

# max_df: Maximum Document Frequency
# ├─ 1.0: Include all words
# ├─ 0.8: Ignore words in >80% of docs
# └─ 0.5: Ignore common words
```

#### Word2Vec Vectorization

**Best for**: Semantic similarity, word relationships

```python
from logai.feature_extraction.log_vectorizer import Word2VecParams

config = VectorizerConfig(
    algo_name='word2vec',
    algo_params=Word2VecParams(
        vector_size=100,       # Embedding dimension
        window=5,             # Context window
        min_count=2,          # Min word frequency
        workers=4,            # Parallel processing
        epochs=5,             # Training epochs
        sg=1                  # 1=skip-gram, 0=CBOW
    )
)

# Output: Dense matrix (n_logs x vector_size)
# Type: float32
# Memory: ~400MB for 10K logs with vector_size=100
```

**Parameters**:

```python
# vector_size: Embedding Dimension
# ├─ Small (50-100): Fast, less information
# ├─ Medium (100-200): Balanced
# └─ Large (300+): Slow, more information

# window: Context Window
# ├─ Small (2-3): Narrow context
# ├─ Medium (5): Balanced (default)
# └─ Large (10+): Broad context

# min_count: Minimum Word Count
# ├─ 1: Include rare words
# ├─ 2-5: Filter rare words (default: 2)
# └─ 10+: Keep only frequent words

# sg: Training Algorithm
# ├─ 1: Skip-gram (better for smaller datasets)
# └─ 0: CBOW (better for large datasets)
```

### Vectorization Examples

```python
# Example 1: Fast TF-IDF (Baseline)
config = VectorizerConfig(
    algo_name='tfidf',
    algo_params={
        'vocab_size': 200,
        'max_df': 0.8  # Ignore very common words
    }
)

# Example 2: Semantic Word2Vec
config = VectorizerConfig(
    algo_name='word2vec',
    algo_params={
        'vector_size': 100,
        'window': 5,
        'min_count': 2
    }
)

# Example 3: Rich TF-IDF Features
config = VectorizerConfig(
    algo_name='tfidf',
    algo_params={
        'vocab_size': 1000,
        'min_df': 2,
        'max_df': 0.9
    }
)
```

---

## Categorical Encoding Configuration

### CategoricalEncoderConfig

```python
from logai.analysis.categorical_encoder import CategoricalEncoderConfig

config = CategoricalEncoderConfig(
    algo_name='label_encoder',  # or 'one_hot', 'ordinal'
    algo_params={}
)
```

### Supported Algorithms

#### Label Encoding

**Best for**: Ordinal categories, clustering input

```python
config = CategoricalEncoderConfig(
    algo_name='label_encoder',
    algo_params={}
)

# Example:
# Code1: [10, 20, 30, 10, 20] → [0, 1, 2, 0, 1]
# Code2: ['A', 'B', 'C', 'A', 'B'] → [0, 1, 2, 0, 1]

# Output: Matrix (n_logs x n_attributes)
# Type: int32
# Memory: ~50MB for 10K logs with 2 attributes
```

#### One-Hot Encoding

**Best for**: Non-ordinal categories, neural networks

```python
config = CategoricalEncoderConfig(
    algo_name='one_hot_encoder',
    algo_params={
        'sparse': False,  # Dense matrix
        'handle_unknown': 'ignore'
    }
)

# Example:
# Code1: [10, 20, 30] → [[1,0,0], [0,1,0], [0,0,1]]
# Code2: ['A', 'B'] → [[1,0], [0,1]]

# Output: Matrix (n_logs x n_features)
# Type: float32
# Memory: ~200MB for 10K logs (depends on cardinality)
```

#### Ordinal Encoding

**Best for**: Ordinal categories with specific order

```python
config = CategoricalEncoderConfig(
    algo_name='ordinal_encoder',
    algo_params={
        'categories': [
            [10, 20, 30],  # Code1 order
            ['A', 'B', 'C']  # Code2 order
        ]
    }
)

# Example:
# Code1: [10, 20, 30] → [0, 1, 2]
# Code2: ['A', 'B', 'C'] → [0, 1, 2]

# Output: Matrix (n_logs x n_attributes)
# Type: float32
# Memory: ~50MB for 10K logs with 2 attributes
```

### Encoding Best Practices

```python
# For Clustering: Use Label Encoding
# ├─ Efficient (small memory footprint)
# └─ Works well with clustering algorithms

# For Neural Networks: Use One-Hot Encoding
# ├─ Better for deep learning
# └─ Preserves category independence

# For Tree-Based: Use Label Encoding
# ├─ Decision trees can handle integer labels
# └─ One-hot is unnecessary

# For Sparse Data: Use One-Hot Sparse
# ├─ Memory efficient
# └─ Better for high-cardinality features
```

### Encoding Examples

```python
# Example 1: Simple Label Encoding
config = CategoricalEncoderConfig(
    algo_name='label_encoder'
)

# Example 2: One-Hot with Sparse Output
config = CategoricalEncoderConfig(
    algo_name='one_hot_encoder',
    algo_params={
        'sparse': True,
        'handle_unknown': 'ignore'
    }
)

# Example 3: Ordinal Encoding with Defined Order
config = CategoricalEncoderConfig(
    algo_name='ordinal_encoder',
    algo_params={
        'categories': [
            ['low', 'medium', 'high'],  # Severity order
            ['ERROR', 'WARNING', 'INFO']  # Log level order
        ]
    }
)
```

---

## Clustering Configuration

### ClusteringConfig

```python
from logai.analysis.clustering import ClusteringConfig

config = ClusteringConfig(
    algo_name='kmeans',  # or 'dbscan', 'birch'
    algo_params={
        'n_clusters': 10
    }
)
```

### Supported Algorithms

#### KMeans Clustering

**Best for**: General purpose, balanced clusters

```python
from logai.analysis.clustering import KMeansParams

config = ClusteringConfig(
    algo_name='kmeans',
    algo_params=KMeansParams(
        n_clusters=10,        # Number of clusters
        init='k-means++',     # Initialization
        n_init=10,            # Number of times algorithm runs
        max_iter=300,         # Maximum iterations
        random_state=42,      # Reproducibility
        verbose=0             # Verbosity
    )
)

# Time: O(n·k·i) where n=logs, k=clusters, i=iterations
# Memory: ~100MB for clusters + centroids
```

**Parameters**:

```python
# n_clusters: Number of Clusters
# ├─ Small (3-5): Broad grouping
# ├─ Medium (10): Balanced (default)
# └─ Large (50+): Fine-grained grouping

# init: Initialization Method
# ├─ 'k-means++': Smart initialization (recommended)
# ├─ 'random': Random initialization
# └─ 'ndarray': Custom initial centroids

# n_init: Number of Initializations
# ├─ Small (1-5): Fast
# ├─ Medium (10): Balanced (default)
# └─ Large (20+): Better convergence

# max_iter: Maximum Iterations
# ├─ Small (100): Fast, may not converge
# ├─ Medium (300): Balanced (default)
# └─ Large (1000): Better convergence
```

#### DBSCAN Clustering

**Best for**: Arbitrary shapes, outlier detection

```python
from logai.analysis.clustering import DBSCANParams

config = ClusteringConfig(
    algo_name='dbscan',
    algo_params=DBSCANParams(
        eps=0.5,              # Neighborhood radius
        min_samples=5,        # Min points in neighborhood
        metric='euclidean',   # Distance metric
        algorithm='auto'      # Algorithm type
    )
)

# Time: O(n²) in worst case
# Memory: ~100MB for distance matrix (large datasets may exceed)
```

**Parameters**:

```python
# eps: Epsilon (Neighborhood Radius)
# ├─ Small (0.1-0.3): Tight neighborhoods
# ├─ Medium (0.5): Balanced (default)
# └─ Large (1.0+): Loose neighborhoods

# min_samples: Minimum Samples in Neighborhood
# ├─ Small (2-3): Include more points
# ├─ Medium (5): Balanced (default)
# └─ Large (10+): Stricter density

# metric: Distance Metric
# ├─ 'euclidean': Straight-line distance
# ├─ 'cosine': Angle-based distance
# └─ 'manhattan': Grid distance
```

#### BIRCH Clustering

**Best for**: Large datasets, hierarchical clustering

```python
from logai.analysis.clustering import BIRCHParams

config = ClusteringConfig(
    algo_name='birch',
    algo_params=BIRCHParams(
        n_clusters=10,         # Number of final clusters
        threshold=0.5,         # Branching threshold
        branching_factor=50,   # Max sub-clusters per node
        compute_labels=True    # Compute cluster labels
    )
)

# Time: O(n)
# Memory: Efficient for large datasets
```

**Parameters**:

```python
# n_clusters: Final Number of Clusters
# threshold: Branching Threshold
# ├─ Small (0.1-0.3): More sub-clusters
# ├─ Medium (0.5): Balanced
# └─ Large (1.0+): Fewer sub-clusters

# branching_factor: Max Sub-clusters
# ├─ Small (10-20): More memory efficient
# ├─ Medium (50): Balanced (default)
# └─ Large (100+): Better accuracy
```

### Determining Optimal Clusters

```python
from sklearn.metrics import silhouette_score, davies_bouldin_score

# Method 1: Elbow Method
import matplotlib.pyplot as plt

inertias = []
silhouette_scores = []
K_range = range(2, 11)

for k in K_range:
    config = ClusteringConfig(
        algo_name='kmeans',
        algo_params={'n_clusters': k}
    )
    # Run clustering
    clusters = clustering.clusters
    
    # Calculate metrics
    silhouette_avg = silhouette_score(vectors, clusters)
    silhouette_scores.append(silhouette_avg)

plt.plot(K_range, silhouette_scores)
plt.xlabel('Number of Clusters (k)')
plt.ylabel('Silhouette Score')
plt.show()

# Best k: Where score plateaus

# Method 2: Silhouette Score
# ├─ Score range: -1 to 1
# ├─ Higher is better
# └─ Look for k with highest score

# Method 3: Davies-Bouldin Index
# ├─ Lower is better
# └─ Ratio of within to between cluster distances

# Method 4: Domain Knowledge
# ├─ Use business requirements
# ├─ Expected number of log types
# └─ Interpretability needs
```

### Clustering Examples

```python
# Example 1: Fast KMeans (10 clusters)
config = ClusteringConfig(
    algo_name='kmeans',
    algo_params={
        'n_clusters': 10,
        'n_init': 10,
        'max_iter': 300
    }
)

# Example 2: DBSCAN (auto-detect clusters)
config = ClusteringConfig(
    algo_name='dbscan',
    algo_params={
        'eps': 0.5,
        'min_samples': 5
    }
)

# Example 3: BIRCH (large datasets)
config = ClusteringConfig(
    algo_name='birch',
    algo_params={
        'n_clusters': 20,
        'threshold': 0.5
    }
)

# Example 4: Hierarchical Clustering
config = ClusteringConfig(
    algo_name='birch',
    algo_params={
        'n_clusters': 5,
        'threshold': 0.3
    }
)
```

---

## Anomaly Detection Configuration

### AnomalyDetectionConfig

```python
from logai.analysis.anomaly_detection import AnomalyDetectionConfig

config = AnomalyDetectionConfig(
    algo_name='isolation_forest',
    algo_params={
        'contamination': 0.1
    }
)
```

### Supported Algorithms

#### Isolation Forest

**Best for**: Unsupervised, high-dimensional data

```python
from logai.analysis.anomaly_detection import IsolationForestParams

config = AnomalyDetectionConfig(
    algo_name='isolation_forest',
    algo_params=IsolationForestParams(
        n_estimators=100,      # Number of trees
        contamination=0.1,     # Expected outlier percentage
        random_state=42,       # Reproducibility
        n_jobs=-1             # Parallel processing
    )
)

# Time: O(n log n)
# Memory: Efficient (~100MB for trees)
```

**Parameters**:

```python
# n_estimators: Number of Trees
# ├─ Small (10-50): Fast, less accurate
# ├─ Medium (100): Balanced (default)
# └─ Large (200+): Slower, more accurate

# contamination: Expected Outlier Percentage
# ├─ Low (0.01-0.05): 1-5% outliers
# ├─ Medium (0.1): 10% outliers (default)
# └─ High (0.3+): 30%+ outliers
```

#### Local Outlier Factor (LOF)

**Best for**: Density-based anomalies

```python
from logai.analysis.anomaly_detection import LOFParams

config = AnomalyDetectionConfig(
    algo_name='local_outlier_factor',
    algo_params=LOFParams(
        n_neighbors=20,        # Number of neighbors
        contamination=0.1,     # Expected outliers
        metric='euclidean'     # Distance metric
    )
)

# Time: O(n²)
# Memory: ~200MB for distance matrix
```

#### Isolation Forest + Clustering Hybrid

**Best for**: Combining cluster anomalies with distribution anomalies

```python
config_if = AnomalyDetectionConfig(
    algo_name='isolation_forest',
    algo_params={'contamination': 0.1}
)

config_clustering = ClusteringConfig(
    algo_name='kmeans',
    algo_params={'n_clusters': 10}
)

# Run both:
# 1. Isolation Forest detects distribution anomalies
# 2. Clustering detects cluster membership anomalies
# 3. Combine results: flag logs in both categories as high-risk
```

### Anomaly Detection Examples

```python
# Example 1: Standard Isolation Forest
config = AnomalyDetectionConfig(
    algo_name='isolation_forest',
    algo_params={
        'n_estimators': 100,
        'contamination': 0.1
    }
)

# Example 2: High Contamination (More Outliers)
config = AnomalyDetectionConfig(
    algo_name='isolation_forest',
    algo_params={
        'n_estimators': 200,
        'contamination': 0.3
    }
)

# Example 3: Low Contamination (Rare Anomalies)
config = AnomalyDetectionConfig(
    algo_name='isolation_forest',
    algo_params={
        'n_estimators': 100,
        'contamination': 0.01
    }
)

# Example 4: LOF for Density-Based Anomalies
config = AnomalyDetectionConfig(
    algo_name='local_outlier_factor',
    algo_params={
        'n_neighbors': 20,
        'contamination': 0.1
    }
)
```

---

## Complete Workflow Examples

### Example 1: BGL Dataset - Default Configuration

```python
from logai.gui.demo.log_clustering import Clustering
from logai.applications.application_interfaces import WorkFlowConfig
from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig
from logai.dataloader.data_loader import PreprocessorConfig
from logai.information_extraction.log_parser import LogParserConfig, DrainParams
from logai.feature_extraction.log_vectorizer import VectorizerConfig
from logai.analysis.categorical_encoder import CategoricalEncoderConfig
from logai.analysis.clustering import ClusteringConfig, KMeansParams

# 1. Data Loading Configuration
loader_config = OpenSetDataLoaderConfig(
    filepath='/data/BGL.log',
    dataset_name='BGL'
)

# 2. Preprocessing Configuration
preproc_config = PreprocessorConfig(
    lowercase=True,
    remove_special_chars=True,
    remove_numbers=False
)

# 3. Log Parsing Configuration
parser_config = LogParserConfig(
    parsing_algorithm='drain',
    parsing_algo_params=DrainParams(
        sim_th=0.4,
        depth=4
    )
)

# 4. Vectorization Configuration
vectorizer_config = VectorizerConfig(
    algo_name='tfidf',
    algo_params={'vocab_size': 500}
)

# 5. Categorical Encoding Configuration
encoder_config = CategoricalEncoderConfig(
    algo_name='label_encoder'
)

# 6. Clustering Configuration
clustering_config = ClusteringConfig(
    algo_name='kmeans',
    algo_params=KMeansParams(n_clusters=10)
)

# 7. Combine into WorkFlowConfig
config = WorkFlowConfig(
    open_set_data_loader_config=loader_config,
    preprocessor_config=preproc_config,
    log_parser_config=parser_config,
    log_vectorizer_config=vectorizer_config,
    categorical_encoder_config=encoder_config,
    clustering_config=clustering_config
)

# 8. Execute
clustering = Clustering()
clustering.execute_clustering(config)

# 9. Access Results
results = clustering.logline_with_clusters
print(f"Found {len(set(results['cluster_id']))} clusters")
print(clustering.get_cluster_summary())
```

### Example 2: HDFS Dataset - Performance Optimized

```python
from logai.gui.demo.log_clustering import Clustering
from logai.applications.application_interfaces import WorkFlowConfig
from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig
from logai.information_extraction.log_parser import LogParserConfig, DrainParams
from logai.feature_extraction.log_vectorizer import VectorizerConfig
from logai.analysis.clustering import ClusteringConfig, KMeansParams

# Optimized for large HDFS dataset (1M+ logs)
config = WorkFlowConfig(
    open_set_data_loader_config=OpenSetDataLoaderConfig(
        filepath='/data/HDFS.log',
        dataset_name='HDFS',
        sample_size=100000  # Sample for faster processing
    ),
    log_parser_config=LogParserConfig(
        parsing_algorithm='drain',
        parsing_algo_params=DrainParams(
            sim_th=0.3,      # More aggressive
            depth=3,         # Shallower tree
            max_children=50  # Fewer children
        )
    ),
    log_vectorizer_config=VectorizerConfig(
        algo_name='tfidf',
        algo_params={'vocab_size': 200}  # Smaller vocab
    ),
    clustering_config=ClusteringConfig(
        algo_name='kmeans',
        algo_params=KMeansParams(
            n_clusters=20,
            n_init=5,       # Fewer initializations
            max_iter=200    # Fewer iterations
        )
    )
)

clustering = Clustering()
clustering.execute_clustering(config)
```

### Example 3: Custom Dataset - Anomaly Detection

```python
from logai.applications.application_interfaces import WorkFlowConfig
from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig
from logai.feature_extraction.log_vectorizer import VectorizerConfig
from logai.analysis.anomaly_detection import AnomalyDetectionConfig, IsolationForestParams

# Custom log format with anomaly detection
config = WorkFlowConfig(
    open_set_data_loader_config=OpenSetDataLoaderConfig(
        filepath='/data/app.log',
        dataset_name='Custom',
        custom_delimiter_regex=r'^\[(?P<timestamp>[^\]]+)\]\s+(?P<level>\w+)\s+(?P<message>.+)$'
    ),
    log_vectorizer_config=VectorizerConfig(
        algo_name='word2vec',
        algo_params={
            'vector_size': 100,
            'window': 5,
            'min_count': 2
        }
    ),
    anomaly_detection_config=AnomalyDetectionConfig(
        algo_name='isolation_forest',
        algo_params=IsolationForestParams(
            n_estimators=100,
            contamination=0.05  # Expect 5% anomalies
        )
    )
)

# Execute anomaly detection
anomaly_detector = LogAnomaly()
anomaly_detector.execute_anomaly_detection(config)

# Access results
anomalies = anomaly_detector.anomalies
scores = anomaly_detector.anomaly_scores
```

### Example 4: Two-Stage Pipeline - Pattern + Clustering

```python
from logai.gui.demo.log_pattern import LogPattern
from logai.gui.demo.log_clustering import Clustering
from logai.applications.application_interfaces import WorkFlowConfig

# Stage 1: Pattern Detection
pattern_config = WorkFlowConfig(
    open_set_data_loader_config=OpenSetDataLoaderConfig(
        filepath='/data/BGL.log',
        dataset_name='BGL'
    ),
    log_parser_config=LogParserConfig(
        parsing_algorithm='drain',
        parsing_algo_params=DrainParams(sim_th=0.5)
    )
)

pattern_detector = LogPattern()
pattern_detector.execute_pattern_detection(pattern_config)
print(f"Found {len(pattern_detector.patterns)} patterns")

# Stage 2: Clustering
clustering_config = WorkFlowConfig(
    # ... same as pattern_config ...
    log_vectorizer_config=VectorizerConfig(algo_name='tfidf'),
    clustering_config=ClusteringConfig(algo_name='kmeans')
)

clustering = Clustering()
clustering.execute_clustering(clustering_config)
print(f"Found {len(set(clustering.clusters))} clusters")
```

---

## Advanced Configuration

### Configuration Validation

```python
from logai.applications.application_interfaces import WorkFlowConfig

# Validate configuration
try:
    config = WorkFlowConfig.from_dict(config_dict)
    config.validate()
    print("Configuration is valid")
except ValueError as e:
    print(f"Configuration error: {e}")
    # Handle error
```

### Configuration Defaults

```python
# Get default configuration
default_config = WorkFlowConfig.get_default()

# Modify specific parameters
default_config.clustering_config.algo_params['n_clusters'] = 20

# Use modified configuration
clustering = Clustering()
clustering.execute_clustering(default_config)
```

### Configuration Presets

```python
# LogAI provides preset configurations for common scenarios

# Preset 1: Quick Analysis
PRESET_QUICK = WorkFlowConfig.get_preset('quick')
# ├─ Small vocabulary (200)
# ├─ Shallow parsing (depth=3)
# ├─ Fewer clusters (5)
# └─ Expected time: 1-2 minutes

# Preset 2: Balanced (Recommended)
PRESET_BALANCED = WorkFlowConfig.get_preset('balanced')
# ├─ Medium vocabulary (500)
# ├─ Medium parsing (depth=4)
# ├─ Moderate clusters (10)
# └─ Expected time: 5-10 minutes

# Preset 3: Accurate
PRESET_ACCURATE = WorkFlowConfig.get_preset('accurate')
# ├─ Large vocabulary (1000)
# ├─ Deep parsing (depth=5)
# ├─ Many clusters (20)
# └─ Expected time: 15-30 minutes

# Preset 4: Production
PRESET_PRODUCTION = WorkFlowConfig.get_preset('production')
# ├─ Monitoring enabled
# ├─ Error handling
# ├─ Caching
# └─ Distributed execution
```

### A/B Testing Configurations

```python
# Test different configurations and compare results

configs = {
    'config_a': WorkFlowConfig(
        clustering_config=ClusteringConfig(
            algo_name='kmeans',
            algo_params={'n_clusters': 10}
        )
    ),
    'config_b': WorkFlowConfig(
        clustering_config=ClusteringConfig(
            algo_name='dbscan',
            algo_params={'eps': 0.5}
        )
    ),
    'config_c': WorkFlowConfig(
        clustering_config=ClusteringConfig(
            algo_name='birch',
            algo_params={'n_clusters': 10}
        )
    )
}

results = {}
for name, config in configs.items():
    clustering = Clustering()
    clustering.execute_clustering(config)
    
    results[name] = {
        'n_clusters': len(set(clustering.clusters)),
        'silhouette': silhouette_score(...),
        'time': elapsed_time
    }

# Compare results
for name, metrics in results.items():
    print(f"{name}: {metrics}")
```

---

## Environment Variables

### Configuration via Environment Variables

```bash
# Data Loading
export LOGAI_DATA_FILEPATH=/data/BGL.log
export LOGAI_DATA_DATASET_NAME=BGL
export LOGAI_DATA_SAMPLE_SIZE=10000

# Preprocessing
export LOGAI_PREPROC_LOWERCASE=true
export LOGAI_PREPROC_REMOVE_SPECIAL=true

# Log Parsing
export LOGAI_PARSER_ALGORITHM=drain
export LOGAI_PARSER_SIM_TH=0.4
export LOGAI_PARSER_DEPTH=4

# Vectorization
export LOGAI_VECTORIZER_ALGO=tfidf
export LOGAI_VECTORIZER_VOCAB_SIZE=500

# Clustering
export LOGAI_CLUSTERING_ALGO=kmeans
export LOGAI_CLUSTERING_N_CLUSTERS=10

# Anomaly Detection
export LOGAI_ANOMALY_ALGO=isolation_forest
export LOGAI_ANOMALY_CONTAMINATION=0.1
```

### Reading from Environment Variables

```python
import os
from logai.applications.application_interfaces import WorkFlowConfig

# Method 1: Manual mapping
config_dict = {
    'open_set_data_loader_config': {
        'filepath': os.getenv('LOGAI_DATA_FILEPATH'),
        'dataset_name': os.getenv('LOGAI_DATA_DATASET_NAME'),
        'sample_size': int(os.getenv('LOGAI_DATA_SAMPLE_SIZE', 10000))
    },
    # ... other configs from environment ...
}
config = WorkFlowConfig.from_dict(config_dict)

# Method 2: Built-in method (if available)
config = WorkFlowConfig.from_environment()
```

---

## Configuration Files

### YAML Configuration File

```yaml
# logai_config.yaml

data_loading:
  filepath: /data/BGL.log
  dataset_name: BGL
  sample_size: 10000

preprocessing:
  lowercase: true
  remove_special_chars: true
  remove_numbers: false
  remove_punctuation: true
  remove_stopwords: false
  stemming: false
  lemmatization: false

log_parsing:
  parsing_algorithm: drain
  parsing_algo_params:
    sim_th: 0.4
    depth: 4
    max_children: 100

vectorization:
  algo_name: tfidf
  algo_params:
    vocab_size: 500
    max_df: 0.8

categorical_encoding:
  algo_name: label_encoder

clustering:
  algo_name: kmeans
  algo_params:
    n_clusters: 10
    n_init: 10
    max_iter: 300
    random_state: 42
```

### Loading YAML Configuration

```python
import yaml
from logai.applications.application_interfaces import WorkFlowConfig

# Load YAML file
with open('logai_config.yaml', 'r') as f:
    config_dict = yaml.safe_load(f)

# Convert to WorkFlowConfig
config = WorkFlowConfig.from_dict(config_dict)

# Use configuration
clustering = Clustering()
clustering.execute_clustering(config)
```

### JSON Configuration File

```json
{
  "open_set_data_loader_config": {
    "filepath": "/data/BGL.log",
    "dataset_name": "BGL",
    "sample_size": 10000
  },
  "log_parser_config": {
    "parsing_algorithm": "drain",
    "parsing_algo_params": {
      "sim_th": 0.4,
      "depth": 4
    }
  },
  "clustering_config": {
    "algo_name": "kmeans",
    "algo_params": {
      "n_clusters": 10
    }
  }
}
```

### Loading JSON Configuration

```python
import json
from logai.applications.application_interfaces import WorkFlowConfig

# Load JSON file
with open('logai_config.json', 'r') as f:
    config_dict = json.load(f)

# Convert to WorkFlowConfig
config = WorkFlowConfig.from_dict(config_dict)
```

---

## Configuration Best Practices

### 1. Start with Defaults

```python
# Begin with preset 'balanced'
config = WorkFlowConfig.get_preset('balanced')

# Test on small sample first
config.open_set_data_loader_config.sample_size = 1000

# Execute to validate
clustering = Clustering()
clustering.execute_clustering(config)

# Review results, then scale up
```

### 2. Document Your Configuration

```python
config = WorkFlowConfig(
    # Data Loading: BGL dataset with 10K samples
    open_set_data_loader_config=OpenSetDataLoaderConfig(
        filepath='/data/BGL.log',
        dataset_name='BGL',
        sample_size=10000
    ),
    
    # Preprocessing: Minimal to preserve log structure
    preprocessor_config=PreprocessorConfig(
        lowercase=True,
        remove_special_chars=False  # Keep structure
    ),
    
    # Parsing: Balanced - good for most cases
    log_parser_config=LogParserConfig(
        parsing_algorithm='drain',
        parsing_algo_params=DrainParams(sim_th=0.4, depth=4)
    ),
    
    # Vectorization: TF-IDF baseline
    log_vectorizer_config=VectorizerConfig(
        algo_name='tfidf',
        algo_params={'vocab_size': 500}
    ),
    
    # Clustering: 10 clusters (tested with silhouette score: 0.65)
    clustering_config=ClusteringConfig(
        algo_name='kmeans',
        algo_params=KMeansParams(n_clusters=10)
    )
)
```

### 3. Version Your Configurations

```python
# Keep configuration versions
CONFIG_V1_BASELINE = {...}
CONFIG_V2_IMPROVED_PARSING = {...}
CONFIG_V3_OPTIMIZED_CLUSTERING = {...}

# Maintain changelog
"""
Configuration Changelog:
- V1: Initial baseline configuration
- V2: Increased sim_th to 0.5 for better template matching
- V3: Changed to 15 clusters (improved silhouette score to 0.72)
"""
```

### 4. Separate Configuration Files by Environment

```
configs/
├── development.yaml      # Local testing
├── staging.yaml         # Pre-production
└── production.yaml      # Production deployment
```

```python
import os

env = os.getenv('ENVIRONMENT', 'development')
config_file = f'configs/{env}.yaml'

with open(config_file, 'r') as f:
    config_dict = yaml.safe_load(f)

config = WorkFlowConfig.from_dict(config_dict)
```

---

## Troubleshooting Configuration Issues

### Issue: Too Many Templates (Parsing)

```python
# Symptom: Too many templates extracted
# Cause: sim_th too high (conservative)
# Solution: Decrease sim_th

# Before
config.log_parser_config.parsing_algo_params.sim_th = 0.6

# After
config.log_parser_config.parsing_algo_params.sim_th = 0.3
```

### Issue: Too Few Clusters

```python
# Symptom: All logs in 1-2 clusters
# Cause: Increase n_clusters

# Before
config.clustering_config.algo_params['n_clusters'] = 5

# After
config.clustering_config.algo_params['n_clusters'] = 20
```

### Issue: Out of Memory

```python
# Symptom: MemoryError during vectorization
# Solution: Reduce vocabulary or sample size

# Reduce vocabulary
config.log_vectorizer_config.algo_params['vocab_size'] = 200

# Or sample data
config.open_set_data_loader_config.sample_size = 50000
```

### Issue: Long Processing Time

```python
# Symptom: Takes too long to complete
# Solution: Use 'quick' preset or reduce parameters

# Use preset
config = WorkFlowConfig.get_preset('quick')

# Or manually reduce:
config.log_parser_config.parsing_algo_params.depth = 3
config.clustering_config.algo_params['n_clusters'] = 5
```

---

**See also**:
- [API Reference](05-API-REFERENCE.md) - Detailed class documentation
- [Data Flows](06-DATA-FLOWS.md) - How data transforms through pipeline
- [Callbacks Guide](09-CALLBACKS-GUIDE.md) - UI callback patterns

---

**Last Updated**: December 16, 2025
**Configuration Version**: 1.0.0
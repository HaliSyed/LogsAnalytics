# Data Flows

Detailed documentation of how data flows through LogAI pipelines. This document includes sequence diagrams, transformation details, and examples.

## Table of Contents

1. [Clustering Data Flow](#clustering-data-flow)
2. [Pattern Detection Flow](#pattern-detection-flow)
3. [Anomaly Detection Flow](#anomaly-detection-flow)
4. [Data Transformations](#data-transformations)
5. [Detailed Pipeline Steps](#detailed-pipeline-steps)
6. [Memory & Performance](#memory--performance)

---

## Clustering Data Flow

### High-Level Overview

The clustering pipeline transforms raw log data into clusters of similar logs.

```
┌──────────────────────────────────────────────────────────────────┐
│                    USER INTERACTION (Dash UI)                     │
│                                                                   │
│  User selects:                                                    │
│  - Log type (BGL, HDFS, Custom)                                  │
│  - Log file                                                       │
│  - Attributes to analyze                                         │
│  - Parsing algorithm (Drain)                                     │
│  - Vectorization method (TF-IDF, Word2Vec)                       │
│  - Clustering algorithm (KMeans, DBSCAN, BIRCH)                  │
│  - Algorithm parameters                                          │
│                                                                   │
│  Clicks: "Run Clustering" button                                 │
└────────────────────────┬─────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────────┐
│                 CALLBACK LAYER: click_run()                       │
│                                                                   │
│  1. Validate all inputs                                          │
│  2. Build WorkFlowConfig from parameters                         │
│  3. Call clustering.execute_clustering(config)                   │
│  4. Catch exceptions, return errors to UI                        │
└────────────────────────┬─────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────────┐
│        APPLICATION LAYER: LogClustering.execute_clustering()      │
│                                                                   │
│  Orchestrates the complete pipeline                              │
└────────────────────────┬─────────────────────────────────────────┘
                         │
          ┌──────────────┴──────────────┐
          │                             │
          ▼                             ▼
    ┌──────────────┐          ┌─────────────────┐
    │ STEP 1:      │          │ Configuration   │
    │ Load Data    │          │ Validation      │
    │              │          │                 │
    │ Input:       │          │ Verify all      │
    │ File path    │          │ configs exist   │
    └──────┬───────┘          └────────┬────────┘
           │                           │
           └───────────┬───────────────┘
                       │
                       ▼
            ┌────────────────────────┐
            │   OpenSetDataLoader    │
            │                        │
            │ Load BGL.log           │
            │ Format: CSV/JSON/Text  │
            │                        │
            │ Returns: LogRecord     │
            │ ├─ body (loglines)    │
            │ ├─ attributes         │
            │ └─ timestamps         │
            └────────┬───────────────┘
                     │
                     ▼
        ┌─────────────────────────────┐
        │ RAW DATA (LogRecord)         │
        │                             │
        │ Logs: 10,000                │
        │ Columns: logline            │
        │ Attributes: Code1, Code2    │
        │ Timestamps: 2025-12-16      │
        │ Memory: ~200 MB             │
        └────────┬────────────────────┘
                 │
                 ▼
            ┌──────────────┐
            │ STEP 2:      │
            │ Preprocess   │
            │              │
            │ Input:       │
            │ LogRecord    │
            └──────┬───────┘
                   │
                   ▼
        ┌──────────────────────┐
        │ Preprocessor         │
        │                      │
        │ - Lowercase text     │
        │ - Remove special     │
        │   characters         │
        │ - Tokenize           │
        │                      │
        │ Output: Cleaned      │
        │ loglines             │
        └────────┬─────────────┘
                 │
                 ▼
        ┌─────────────────────────────┐
        │ PREPROCESSED DATA           │
        │                             │
        │ logline: ['error occurred', │
        │           'warning issued'] │
        │ Memory: ~200 MB             │
        └────────┬────────────────────┘
                 │
                 ▼
            ┌──────────────┐
            │ STEP 3:      │
            │ Parse Logs   │
            │              │
            │ Algorithm:   │
            │ Drain        │
            └──────┬───────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │ LogParser (Drain)        │
        │                          │
        │ - Extract log template   │
        │ - Assign template IDs    │
        │ - Count occurrences      │
        │                          │
        │ Output:                  │
        │ ├─ Template IDs          │
        │ ├─ Templates             │
        │ └─ Counts                │
        └────────┬─────────────────┘
                 │
                 ▼
        ┌──────────────────────────────┐
        │ PARSED DATA                  │
        │                              │
        │ logline: [parsed template]   │
        │ template_id: [0, 1, 0, 2...] │
        │ template_count: {0: 5000,    │
        │                  1: 3000,    │
        │                  2: 2000}    │
        │ Memory: ~250 MB              │
        └────────┬─────────────────────┘
                 │
                 ▼
            ┌──────────────┐
            │ STEP 4:      │
            │ Vectorize    │
            │              │
            │ Method:      │
            │ TF-IDF       │
            └──────┬───────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │ LogVectorizer            │
        │                          │
        │ - Build TF-IDF model     │
        │ - Fit on templates       │
        │ - Transform to vectors   │
        │                          │
        │ Output:                  │
        │ Dense vectors (10K x d)  │
        │ where d = vocab size     │
        └────────┬─────────────────┘
                 │
                 ▼
        ┌──────────────────────────────┐
        │ VECTORIZED DATA              │
        │                              │
        │ vectors: np.array shape      │
        │          (10000, 500)        │
        │                              │
        │ values: TF-IDF scores        │
        │         [0.1, 0.05, ...]     │
        │                              │
        │ Memory: ~400 MB              │
        └────────┬─────────────────────┘
                 │
                 ▼
            ┌──────────────────┐
            │ STEP 5:          │
            │ Encode           │
            │ Attributes       │
            │                  │
            │ Encoding:        │
            │ Label Encoder    │
            └──────┬───────────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │ CategoricalEncoder       │
        │                          │
        │ - Fit on attributes      │
        │ - Encode to integers     │
        │                          │
        │ Code1 values:            │
        │ [10, 20, 30] → [0, 1, 2] │
        │                          │
        │ Code2 values:            │
        │ [A, B, A] → [0, 1, 0]    │
        └────────┬─────────────────┘
                 │
                 ▼
        ┌──────────────────────────────┐
        │ ENCODED ATTRIBUTES           │
        │                              │
        │ encoded_attr: np.array       │
        │ shape: (10000, 2)            │
        │                              │
        │ values: [0, 1], [1, 0], ...  │
        │ Memory: ~100 MB              │
        └────────┬─────────────────────┘
                 │
                 ▼
            ┌──────────────────┐
            │ STEP 6:          │
            │ Combine          │
            │ Features         │
            │                  │
            │ Concatenate:     │
            │ Vectors +        │
            │ Attributes       │
            └──────┬───────────┘
                   │
                   ▼
        ┌──────────────────────────────┐
        │ COMBINED FEATURES            │
        │                              │
        │ features: np.array           │
        │ shape: (10000, 502)          │
        │                              │
        │ 500 TF-IDF cols +            │
        │ 2 encoded attribute cols     │
        │                              │
        │ Memory: ~500 MB              │
        └────────┬─────────────────────┘
                 │
                 ▼
            ┌──────────────────┐
            │ STEP 7:          │
            │ Cluster          │
            │                  │
            │ Algorithm:       │
            │ KMeans           │
            │ k = 10           │
            └──────┬───────────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │ KMeans Clustering        │
        │                          │
        │ - Initialize centroids   │
        │ - Assign to nearest      │
        │ - Update centroids       │
        │ - Repeat until converge  │
        │                          │
        │ Output:                  │
        │ Cluster assignments [0-9]│
        └────────┬─────────────────┘
                 │
                 ▼
        ┌──────────────────────────────┐
        │ CLUSTER RESULTS              │
        │                              │
        │ cluster_id: [0, 1, 0, 2...] │
        │ shape: (10000,)              │
        │                              │
        │ Cluster distribution:        │
        │ 0: 5000 (50%)               │
        │ 1: 3000 (30%)               │
        │ 2: 2000 (20%)               │
        │                              │
        │ Memory: ~50 MB               │
        └────────┬─────────────────────┘
                 │
                 ▼
        ┌──────────────────────────────┐
        │ COMBINE WITH ORIGINAL DATA   │
        │                              │
        │ results: DataFrame           │
        │ Columns:                     │
        │ ├─ logline (original)        │
        │ ├─ cluster_id                │
        │ ├─ Code1 (attribute)         │
        │ ├─ Code2 (attribute)         │
        │ └─ timestamp                 │
        │                              │
        │ Memory: ~300 MB              │
        └────────┬─────────────────────┘
                 │
                 ▼
        ┌──────────────────────────────┐
        │ APPLICATION LAYER RETURNS    │
        │ clustering object with:      │
        │ ├─ clusters (Series)         │
        │ ├─ loglines (DataFrame)      │
        │ ├─ attributes (DataFrame)    │
        │ ├─ timestamps (Series)       │
        │ └─ results (combined)        │
        └────────┬─────────────────────┘
                 │
                 ▼
        ┌──────────────────────────────┐
        │ CALLBACK LAYER               │
        │ Format results for UI        │
        │ Create visualizations        │
        └────────┬─────────────────────┘
                 │
                 ▼
        ┌──────────────────────────────┐
        │ UI LAYER                     │
        │ Display:                     │
        │ ├─ Pie chart (clusters)      │
        │ ├─ Cluster summary table     │
        │ ├─ Attribute dropdown        │
        │ └─ Sample logs per cluster   │
        └──────────────────────────────┘
```

### Detailed Sequence Diagram

```
User        Callback       Application    Pipeline       Algorithm    UI
 │              │               │              │             │        │
 │──Click Run──>│               │              │             │        │
 │              │               │              │             │        │
 │              ├─Validate──────>│              │             │        │
 │              │<──Valid────────┤              │             │        │
 │              │                │              │             │        │
 │              ├─Build Config──>│              │             │        │
 │              │                │              │             │        │
 │              │                ├─Load────────>│             │        │
 │              │                │<─LogRecord──┤             │        │
 │              │                │              │             │        │
 │              │                ├─Preprocess─>│             │        │
 │              │                │<─Cleaned───┤             │        │
 │              │                │              │             │        │
 │              │                ├─Parse──────>│             │        │
 │              │                │<─Templates─┤             │        │
 │              │                │              │             │        │
 │              │                ├─Vectorize─>│             │        │
 │              │                │<─Vectors───┤             │        │
 │              │                │              │             │        │
 │              │                ├─Encode────>│             │        │
 │              │                │<─Encoded───┤             │        │
 │              │                │              │             │        │
 │              │                ├─Cluster────────────────>│         │
 │              │                │              │<─Clusters─┤         │
 │              │                │              │             │        │
 │              │<─Results───────┤              │             │        │
 │              │                │              │             │        │
 │              ├─Format & Render─────────────────────────────────────>│
 │              │                │              │             │        │
 │<─Display Results─────────────────────────────────────────────────┤
 │              │                │              │             │        │
```

---

## Pattern Detection Flow

### Overview

```
Raw Logs
    │
    ├─> Load Data ─────────────────> LogRecord
    │
    ├─> Preprocess ────────────────> Clean Text
    │
    ├─> Parse (Drain) ─────────────> Templates + Counts
    │
    └─> Generate Report ───────────> Pattern Summary
            │
            ├─ Most common templates
            ├─ Template frequencies
            ├─ Example logs per template
            └─ Pattern statistics
```

### Detailed Flow

```python
# User selects options in UI
log_type = "BGL"
file = "BGL_2000.log"
attributes = ["Code1", "Code2"]

# Callback triggers pattern detection
config = build_config(log_type, file)

# Application orchestrates
pattern_detector = LogPattern()
pattern_detector.execute_pattern_detection(config)

# Results
templates = pattern_detector.patterns  # DataFrame with templates
details = pattern_detector.get_pattern_details(template_id=0)

# UI displays
# - Top 10 templates
# - Example logs for each
# - Frequency chart
# - Filter by attributes
```

### Data Transformation in Pattern Detection

```
Input: 10,000 raw log lines
    │
    ├─> Text normalization
    │   [error occurred] → [error occurred]
    │   [Warning: System failure] → [warning system failure]
    │
    ├─> Template extraction (Drain)
    │   Extract tokens: [error, occurred]
    │   Build template: "error occurred"
    │
    ├─> Count occurrences
    │   Template A: 5,000 logs
    │   Template B: 3,000 logs
    │   Template C: 2,000 logs
    │
    └─> Generate statistics
        Top templates: [A, B, C]
        Percentages: [50%, 30%, 20%]
        Examples: [sample_1, sample_2, ...]
```

---

## Anomaly Detection Flow

### Overview

```
Raw Logs
    │
    ├─> Load & Preprocess ─────────> Clean Data
    │
    ├─> Vectorize ─────────────────> Feature Vectors
    │
    ├─> Detect Anomalies ──────────> Anomaly Scores (0-1)
    │   (IsolationForest)
    │
    ├─> Apply Threshold ───────────> Anomaly Flags (True/False)
    │   (threshold = 0.7)
    │
    └─> Generate Report ───────────> Anomaly Summary
            │
            ├─ Anomalous logs
            ├─ Anomaly scores
            ├─ Distribution chart
            └─ Top anomalies
```

### Anomaly Scoring

```
Feature Vector (Normalized)
    │
    ├─> IsolationForest
    │   ├─ Isolation path length
    │   ├─ Anomaly score = path_length / average_path_length
    │   ├─ Score range: 0 (normal) to 1 (anomalous)
    │   │
    │   └─ Example scores:
    │       Normal log:    0.2 (short path - easy to isolate)
    │       Anomalous log: 0.8 (long path - hard to isolate)
    │
    └─> Threshold Application
        if score > 0.7: anomaly = True
        else: anomaly = False
```

### Detailed Anomaly Detection Steps

```python
# Step 1: Load and preprocess
logrecord = loader.load_data()  # 10,000 logs
cleaned = preprocessor.clean(logrecord)

# Step 2: Vectorize
vectors = vectorizer.vectorize(cleaned.body)  # (10000, 500)

# Step 3: Fit anomaly detector
detector = IsolationForest(contamination=0.1)
anomaly_scores = detector.score_samples(vectors)  # (10000,) with range [-1, 0]

# Step 4: Normalize scores to [0, 1]
normalized_scores = (anomaly_scores + 1) / 2  # Now: 0 = normal, 1 = anomalous

# Step 5: Apply threshold
threshold = 0.7
anomaly_flags = normalized_scores > threshold

# Results
anomalies = logrecord[anomaly_flags]  # ~1,000 anomalous logs (10%)
print(f"Found {len(anomalies)} anomalies")
```

---

## Data Transformations

### Text Preprocessing

```
Input:  "2025-12-16 10:00:00 [ERROR] System failure on node-005"
         │
         ├─> Lowercase
         │   "2025-12-16 10:00:00 [error] system failure on node-005"
         │
         ├─> Remove special characters
         │   "2025 12 16 10 00 00 error system failure on node 005"
         │
         ├─> Tokenize
         │   ["2025", "12", "16", "10", "00", "00", "error", "system", "failure", "on", "node", "005"]
         │
         ├─> Remove stopwords (optional)
         │   ["error", "system", "failure", "node"]
         │
         └─> Join
             "error system failure node"

Output: "error system failure node"
```

### Template Extraction (Drain)

```
Logs:
  1. "Connection error from 192.168.1.1"
  2. "Connection error from 192.168.1.2"
  3. "Connection error from 192.168.1.3"
  4. "Connection error timeout"

Processing:
  ├─ Build suffix tree by token
  ├─ Match similar logs
  │  Similarity(log1, log2) = 3/4 = 0.75 > threshold (0.4) → Similar
  │
  ├─ Extract template
  │  Common: "Connection error" + variable "from"
  │  Template: "Connection error <*>"
  │
  └─ Assign IDs
     Log 1, 2, 3 → Template ID 0
     Log 4 → Template ID 1

Output:
  Template 0: "Connection error <*>" (3 occurrences)
  Template 1: "Connection error timeout" (1 occurrence)
```

### Vectorization (TF-IDF)

```
Templates:
  1. ["error", "occurred"]
  2. ["warning", "issued"]
  3. ["error", "timeout"]

Vocabulary:
  {error: 0, occurred: 1, warning: 2, issued: 3, timeout: 4}

TF-IDF Calculation:
  Doc 1: "error occurred"
    TF: {error: 1/2, occurred: 1/2}
    IDF: {error: log(3/2), occurred: log(3/1)}
    TF-IDF: [0.176, 0.405, 0, 0, 0]

  Doc 2: "warning issued"
    TF-IDF: [0, 0, 0.405, 0.176, 0]

  Doc 3: "error timeout"
    TF-IDF: [0.176, 0, 0, 0, 0.405]

Output Matrix (3 docs x 5 vocab):
  [[0.176, 0.405, 0.000, 0.000, 0.000],
   [0.000, 0.000, 0.405, 0.176, 0.000],
   [0.176, 0.000, 0.000, 0.000, 0.405]]
```

### Categorical Encoding

```
Input Attributes:
  Code1: [10, 20, 30, 10, 20]
  Code2: ['A', 'B', 'A', 'C', 'B']

Label Encoding:
  Code1: {10→0, 20→1, 30→2}
         [0, 1, 2, 0, 1]

  Code2: {'A'→0, 'B'→1, 'C'→2}
         [0, 1, 0, 2, 1]

Output:
  [[0, 0],
   [1, 1],
   [2, 0],
   [0, 2],
   [1, 1]]
```

### Feature Combination

```
TF-IDF Vectors (logs x 500):
  [[0.1, 0.05, 0.2, ..., 0.15],
   [0.2, 0.1, 0.05, ..., 0.25],
   ...]

Encoded Attributes (logs x 2):
  [[0, 0],
   [1, 1],
   ...]

Combined Features (logs x 502):
  [[0.1, 0.05, 0.2, ..., 0.15, 0, 0],
   [0.2, 0.1, 0.05, ..., 0.25, 1, 1],
   ...]
```

### Clustering Assignment

```
Combined Features (10,000 x 502)
    │
    ├─> Initialize K=10 centroids
    │   Random selection or K-means++
    │
    ├─> Iteration 1: Assign to nearest centroid
    │   Distance metric: Euclidean
    │   Log 1 → Cluster 0 (nearest)
    │   Log 2 → Cluster 3
    │   ...
    │
    ├─> Update centroids
    │   Centroid_0 = mean(logs assigned to cluster 0)
    │
    ├─> Repeat until convergence
    │   When centroid movement < threshold
    │
    └─> Final Assignments
        [[0, 1, 0, 2, ..., 3, 1, 0]]
        Length: 10,000
        Values: 0-9 (cluster IDs)
```

---

## Detailed Pipeline Steps

### Step 1: Data Loading

**Input**: File path, dataset name
**Output**: LogRecord

```python
# File: /data/BGL_2000.log
# Format: tab-separated values

Raw File:
  2025-12-16 10:00:00	C1	error occurred
  2025-12-16 10:01:00	C2	warning issued
  ...

Processing:
  ├─ Read file
  ├─ Parse columns based on dataset type
  ├─ Create DataFrame
  └─ Extract timestamps, attributes

LogRecord:
  body = DataFrame({'logline': ['error occurred', 'warning issued', ...]})
  attributes = DataFrame({'Code': ['C1', 'C2', ...]})
  timestamps = Series([2025-12-16 10:00:00, 2025-12-16 10:01:00, ...])
```

### Step 2: Preprocessing

**Input**: LogRecord
**Output**: Cleaned loglines

```python
# Configuration
config.preprocessor_config = PreprocessorConfig(
    lowercase=True,
    remove_special_chars=True,
    remove_numbers=False,
    custom_delimiters_regex=None
)

# Process each logline
original = "2025-12-16 10:00:00 [ERROR] System <failure> on node-005"

# Lowercase
"2025-12-16 10:00:00 [error] system <failure> on node-005"

# Remove special characters
"2025 12 16 10 00 00 error system failure on node 005"

# Remove extra whitespace
"2025 12 16 10 00 00 error system failure on node 005"

cleaned = "error system failure node"  # After additional filtering
```

### Step 3: Parsing (Drain Algorithm)

**Input**: Cleaned loglines
**Output**: Templates and template IDs

```python
# Configuration
config.log_parser_config = LogParserConfig(
    parsing_algorithm='drain',
    parsing_algo_params=DrainParams(
        sim_th=0.4,  # Similarity threshold
        depth=4      # Tree depth
    )
)

# Algorithm:
# 1. Build parse tree
# 2. For each log, find matching template
#    - Start at root
#    - Navigate tree by token count
#    - Find best matching template (>= sim_th)
# 3. If no match, create new template
# 4. Update tree

Input Logs:
  "Connection error from server 192.168.1.1"
  "Connection error from server 192.168.1.2"
  "Connection error from server 192.168.1.3"
  "Connection timeout occurred"
  "Connection error from server 192.168.1.4"

Output Templates:
  Template 0: "Connection error from server <*>" (4 occurrences)
  Template 1: "Connection timeout occurred" (1 occurrence)

Template Assignments:
  [0, 0, 0, 1, 0]
```

### Step 4: Vectorization

**Input**: Templates (parsed loglines)
**Output**: Dense feature vectors

```python
# Configuration
config.log_vectorizer_config = VectorizerConfig(
    algo_name='tfidf',  # or 'word2vec'
    vocab_size=500
)

# TF-IDF Method:
# 1. Build vocabulary from templates
# 2. Calculate term frequencies
# 3. Calculate inverse document frequencies
# 4. Compute TF-IDF for each document

# Vocabulary (first 5):
{
  'connection': 0,
  'error': 1,
  'from': 2,
  'server': 3,
  'timeout': 4,
  ...
  (500 total)
}

# Template 0: "Connection error from server <*>"
# Tokens: ['connection', 'error', 'from', 'server']
# Vector: [0.25, 0.25, 0.25, 0.25, 0, 0, ..., 0]
#         [1/4, 1/4, 1/4, 1/4, 0, 0, ...]

# Output: Matrix (num_logs x 500)
```

### Step 5: Categorical Encoding

**Input**: Categorical attributes
**Output**: Numerical encoded attributes

```python
# Configuration
config.categorical_encoder_config = CategoricalEncoderConfig(
    algo_name='label_encoder'
)

# Input attributes:
Code1_values = [10, 20, 30, 10, 20, 30]
Code2_values = ['A', 'B', 'C', 'A', 'B', 'C']

# Fit encoder:
# Code1 mapping: {10:0, 20:1, 30:2}
# Code2 mapping: {'A':0, 'B':1, 'C':2}

# Transform:
Code1_encoded = [0, 1, 2, 0, 1, 2]
Code2_encoded = [0, 1, 2, 0, 1, 2]

# Output: Matrix (num_logs x num_attributes)
[[0, 0],
 [1, 1],
 [2, 2],
 [0, 0],
 [1, 1],
 [2, 2]]
```

### Step 6: Clustering

**Input**: Combined feature matrix
**Output**: Cluster assignments

```python
# Configuration
config.clustering_config = ClusteringConfig(
    algo_name='kmeans',
    algo_params=KMeansParams(
        n_clusters=10,
        random_state=42,
        max_iter=300
    )
)

# Input matrix shape: (10000, 502)
# - 500 TF-IDF features
# - 2 encoded attributes

# KMeans algorithm:
# 1. Initialize 10 random centroids
# 2. Assign each log to nearest centroid
# 3. Recompute centroids
# 4. Repeat until convergence

# Output: Cluster assignments
cluster_ids = [0, 1, 0, 2, 3, 0, 1, 2, ...]  # length: 10000
# Each value: 0-9 (cluster ID)

# Cluster distribution:
Cluster 0: 5000 logs (50%)
Cluster 1: 3000 logs (30%)
Cluster 2: 1500 logs (15%)
Cluster 3: 500 logs (5%)
...
```

---

## Memory & Performance

### Memory Usage Per Step

```
Step 1: Load Data
  LogRecord: ~200 MB
  Total: ~200 MB

Step 2: Preprocess
  Cleaned loglines: ~200 MB
  Total: ~400 MB (original + cleaned)

Step 3: Parse
  Templates: ~50 MB
  Template IDs: ~40 MB
  Total: ~490 MB

Step 4: Vectorize
  TF-IDF matrix: ~400 MB (10K x 500 float32)
  Vocabulary: ~10 MB
  Total: ~900 MB

Step 5: Encode
  Encoded attributes: ~100 MB
  Encoder mappings: ~1 MB
  Total: ~1000 MB

Step 6: Combine Features
  Combined matrix: ~500 MB (10K x 502 float32)
  Total: ~1500 MB

Step 7: Cluster
  Cluster assignments: ~50 MB
  Centroids: ~5 MB
  Total: ~1555 MB

Final Results: ~300 MB (downsampled for display)
```

### Time Complexity

| Step | Time | Notes |
|------|------|-------|
| Load | O(n) | Linear in file size |
| Preprocess | O(n·m) | n logs, m tokens each |
| Parse | O(n·m log m) | n logs, m tokens, tree depth |
| Vectorize | O(n·v) | n logs, v vocabulary size |
| Encode | O(n·a) | n logs, a attributes |
| Cluster | O(n·k·i) | n logs, k clusters, i iterations |

### Performance Optimization

```python
# For 100K+ logs, consider:

# 1. Sampling
logs_sample = logs[:10000]  # Sample first 10K
clustering.execute(sample_config)

# 2. Batch processing
batch_size = 1000
for i in range(0, len(logs), batch_size):
    batch = logs[i:i+batch_size]
    process_batch(batch)

# 3. Vectorization
# Use numpy vectorized operations
# Avoid loops over rows

# 4. Dimensionality reduction
from sklearn.decomposition import PCA
pca = PCA(n_components=100)
reduced = pca.fit_transform(vectors)

# 5. Sampling for clustering
sample_vectors = vectors[::10]  # Every 10th log
clustering.execute(sample_config)
```

---

## Error Handling in Data Flows

### At Each Stage

```
Stage: Load Data
  Error: FileNotFoundError
  Handle: Return user-friendly message "File not found"
  
Stage: Preprocess
  Error: Empty loglines
  Handle: Return error "No valid logs found"
  
Stage: Parse
  Error: Invalid template extraction
  Handle: Use fallback parsing method
  
Stage: Vectorize
  Error: Vocabulary too large
  Handle: Reduce vocabulary size
  
Stage: Encode
  Error: Unknown category value
  Handle: Use 'unknown' category
  
Stage: Cluster
  Error: Convergence failed
  Handle: Increase max_iter or reduce n_clusters
```

---

## Data Flow Examples

### Example 1: Small Dataset (1,000 logs)

```
Load: 1,000 logs → 20 MB
Preprocess: → 20 MB
Parse: → 40 MB (fewer templates)
Vectorize: → 40 MB (smaller vocabulary)
Encode: → 5 MB
Combine: → 50 MB
Cluster: → 10 MB

Total: ~185 MB
Time: ~2-5 seconds
```

### Example 2: Medium Dataset (100,000 logs)

```
Load: 100,000 logs → 200 MB
Preprocess: → 200 MB
Parse: → 150 MB (more templates)
Vectorize: → 400 MB (larger vocabulary)
Encode: → 50 MB
Combine: → 500 MB
Cluster: → 100 MB

Total: ~1.6 GB
Time: ~30-60 seconds
```

### Example 3: Large Dataset (1,000,000 logs)

```
Load: 1,000,000 logs → 2 GB
Preprocess: → 2 GB
Parse: → 1 GB
Vectorize: → 4 GB
Encode: → 500 MB
Combine: → 5 GB
Cluster: → 1 GB

Total: ~15.5 GB
Time: ~5-15 minutes

Recommendation: Use sampling or batch processing
```

---

## Monitoring Data Flow

### Debug Logging

```python
# Enable detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Each step logs:
# - Input shape/size
# - Output shape/size
# - Processing time
# - Errors/warnings
```

### Checkpointing

```python
# Save intermediate results
def execute_with_checkpoints(config):
    # Step 1: Load
    logrecord = loader.load_data()
    joblib.dump(logrecord, 'checkpoint_1_loaded.pkl')
    
    # Step 2: Preprocess
    logrecord = preprocessor.fit_transform(logrecord)
    joblib.dump(logrecord, 'checkpoint_2_preprocessed.pkl')
    
    # ... and so on
    
    # If process fails, can resume from checkpoint
    logrecord = joblib.load('checkpoint_2_preprocessed.pkl')
```

---

**See also**:
- [API Reference](05-API-REFERENCE.md) - Detailed class/method documentation
- [System Architecture](03-SYSTEM-ARCHITECTURE.md) - High-level architecture
- [Configuration Guide](08-CONFIGURATION.md) - Configuration options

---

**Last Updated**: December 16, 2025
**Data Flow Version**: 1.0.0
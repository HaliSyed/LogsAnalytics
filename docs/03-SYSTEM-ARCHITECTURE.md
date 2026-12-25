# System Architecture

## 🏗 Architecture Overview

LogAI follows a **layered modular architecture** designed for clarity, maintainability, and extensibility. The system is organized into distinct layers, each with specific responsibilities.

## 📐 High-Level Architecture Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                    WEB UI LAYER                               │
│            (Dash / Bootstrap / Plotly)                       │
│  ┌──────────────┬──────────────┬──────────────┐              │
│  │  Clustering  │   Pattern    │   Anomaly    │              │
│  │     Tab      │   Detection  │  Detection   │              │
│  └──────────────┴──────────────┴──────────────┘              │
└─────────────────────┬────────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────────┐
│              CALLBACK LAYER                                   │
│  (Dash Callbacks - State Management & User Interactions)     │
│  ┌──────────────────────────────────────────────────┐       │
│  │  clustering.py  │  pattern.py  │  anomaly.py    │       │
│  │  (Get attrs,    │  (Run        │  (Run          │       │
│  │   Run clustering)  pattern)       anomaly)      │       │
│  └──────────────────────────────────────────────────┘       │
└─────────────────────┬────────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────────┐
│            APPLICATION LAYER                                  │
│     (High-level workflows and orchestration)                 │
│  ┌──────────────┬──────────────┬──────────────┐             │
│  │LogClustering │ LogAnomaly   │LogSummarizer │             │
│  │ (Coordinator)│ (Coordinator)│(Coordinator) │             │
│  └──────────────┴──────────────┴──────────────┘             │
│                                                              │
│  WorkFlowConfig (Configuration management)                  │
└─────────────────────┬────────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────────┐
│        PROCESSING PIPELINE LAYER                              │
│   (Data transformation and feature extraction)               │
│  ┌──────────────┬──────────────┬──────────────┐             │
│  │DataLoader    │Preprocessor  │FeatureExtractor           │
│  │(Read files)  │(Clean text)  │(Group data) │             │
│  └──────────────┴──────────────┴──────────────┘             │
│  ┌──────────────┬──────────────┬──────────────┐             │
│  │LogParser     │LogVectorizer │CategoricalEncoder         │
│  │(Parse logs)  │(Vectorize)   │(Encode attrs) │           │
│  └──────────────┴──────────────┴──────────────┘             │
└─────────────────────┬────────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────────┐
│         ALGORITHM LAYER                                       │
│   (Machine learning algorithms)                              │
│  ┌──────────────┬──────────────┬──────────────┐             │
│  │ Clustering   │ Anomaly      │  Analysis    │             │
│  │ Algorithms   │ Algorithms   │  Algorithms  │             │
│  │(KMeans,      │(Isolation    │ (Trends,     │             │
│  │ DBSCAN,BIRCH)│ Forest, LOF) │ Patterns)    │             │
│  └──────────────┴──────────────┴──────────────┘             │
└─────────────────────┬────────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────────┐
│          UTILITIES LAYER                                      │
│   (Helper functions and constants)                           │
│  ┌──────────────┬──────────────┬──────────────┐             │
│  │ Constants    │ Functions    │  Interfaces  │             │
│  └──────────────┴──────────────┴──────────────┘             │
└─────────────────────┬────────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────────┐
│          DATA LAYER                                           │
│   (Files, DataFrames, Cache)                                 │
│  ┌──────────────┬──────────────┬──────────────┐             │
│  │ Log Files    │ DataFrames   │   Cache      │             │
│  │(BGL, HDFS)   │ (In-Memory)  │  (Results)   │             │
│  └──────────────┴──────────────┴──────────────┘             │
└──────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow Through Layers

```
User Input
    ↓
[UI Layer] → User selects file and parameters
    ↓
[Callback Layer] → Validates input, builds config
    ↓
[Application Layer] → Coordinates workflow
    ↓
[Processing Pipeline] → Sequential data transformation
    ├─ Load data
    ├─ Preprocess
    ├─ Parse
    ├─ Vectorize
    └─ Encode
    ↓
[Algorithm Layer] → Apply ML algorithm
    ↓
[Data Layer] → Store results
    ↓
[UI Layer] → Display results to user
```

## 🔷 Layer Responsibilities

### Layer 1: Web UI Layer

**Location**: `logai/gui/pages/`

**Responsibility**: User interface and interaction

**Components**:
- Clustering tab (cluster visualization and controls)
- Pattern detection tab (template display)
- Anomaly detection tab (anomaly highlights)
- File selection and parameter controls
- Result visualization (charts, tables, modals)

**Does**:
- Renders Dash components
- Handles user interactions
- Displays results
- Shows error messages

**Doesn't**:
- Process data
- Execute algorithms
- Validate configurations
- Manage state

**Example**:
```python
# logai/gui/pages/clustering.py
def create_clustering_layout():
    return html.Div([
        dcc.Dropdown(id="log-type-select"),
        dcc.Dropdown(id="file-select"),
        dcc.Dropdown(id="attribute-name-options"),
        html.Button("Run Clustering", id="clustering-btn"),
        html.Div(id="clustering-attribute-options"),  # Results here
    ])
```

### Layer 2: Callback Layer

**Location**: `logai/gui/callbacks/`

**Responsibility**: Event handling and state management

**Components**:
- `clustering.py`: Clustering callbacks
- `pattern.py`: Pattern detection callbacks
- `anomaly_detection.py`: Anomaly detection callbacks

**Does**:
- Listen for user events
- Validate inputs
- Build configurations
- Call application layer
- Handle errors gracefully
- Update UI components

**Doesn't**:
- Process data (delegates to applications)
- Store persistent state (except in Dash stores)
- Implement algorithms

**Example**:
```python
# logai/gui/callbacks/clustering.py
@callback(
    Output("clustering-attribute-options", "children"),
    Input("clustering-btn", "n_clicks"),
    State("file-select", "value"),
)
def click_run(n_clicks, filename):
    # Validate input
    if not filename:
        return html.Div("Select a file first")
    
    # Build config
    config = WorkFlowConfig(...)
    
    # Call application
    log_clustering.execute_clustering(config)
    
    # Return results
    return create_results_component(log_clustering.results)
```

### Layer 3: Application Layer

**Location**: `logai/applications/`

**Responsibility**: High-level workflow coordination

**Components**:
- `log_clustering.py`: Clustering workflow
- `log_anomaly_detection.py`: Anomaly detection workflow
- `auto_log_summarization.py`: Summarization workflow
- `application_interfaces.py`: Configuration classes (WorkFlowConfig)

**Does**:
- Orchestrates processing pipeline
- Manages configuration
- Coordinates algorithm selection
- Stores intermediate results
- Provides high-level API

**Doesn't**:
- Implement algorithms
- Handle UI directly
- Validate user input

**Example**:
```python
# logai/applications/log_clustering.py
class LogClustering:
    def execute_workflow(self, config: WorkFlowConfig):
        # Load
        logrecord = self._load_data(config)
        
        # Process
        logrecord = self._preprocess(logrecord, config)
        logrecord = self._parse(logrecord, config)
        logrecord = self._vectorize(logrecord, config)
        logrecord = self._encode(logrecord, config)
        
        # Analyze
        clusters = self._cluster(logrecord, config)
        
        # Store
        self.results = clusters
        return clusters
```

### Layer 4: Processing Pipeline Layer

**Location**: `logai/information_extraction/`, `logai/preprocess/`

**Responsibility**: Data transformation and feature extraction

**Components**:
- `dataloader`: Load data from files
- `preprocessor`: Clean and normalize text
- `log_parser`: Extract structure (Drain algorithm)
- `log_vectorizer`: Convert to vectors (TF-IDF, Word2Vec)
- `categorical_encoder`: Encode categorical attributes

**Does**:
- Transforms data
- Extracts features
- Validates data integrity
- Handles format conversions

**Doesn't**:
- Make high-level decisions
- Choose algorithms
- Display results

**Example**:
```python
# Pipeline in action
logrecord = loader.load_data()           # Raw data
logrecord = preprocessor.fit_transform(logrecord)  # Clean
logrecord = parser.fit_transform(logrecord)        # Parse
logrecord = vectorizer.fit_transform(logrecord)    # Vectorize
logrecord = encoder.fit_transform(logrecord)       # Encode
```

### Layer 5: Algorithm Layer

**Location**: `logai/algorithms/`, `logai/analysis/`

**Responsibility**: Machine learning algorithms

**Components**:
- Clustering algorithms (KMeans, DBSCAN, BIRCH)
- Anomaly detection algorithms (Isolation Forest, LOF)
- Analysis algorithms (trend detection, pattern analysis)

**Does**:
- Implements ML algorithms
- Provides algorithm selection
- Returns predictions/clusters

**Doesn't**:
- Preprocess data
- Coordinate workflows
- Handle UI

**Example**:
```python
# logai/algorithms/clustering_algo/kmeans.py
class KMeans:
    def fit(self, X: np.ndarray, n_clusters: int):
        # KMeans implementation
        self.model = sklearn.cluster.KMeans(n_clusters)
        return self.model.fit_predict(X)
```

### Layer 6: Utilities Layer

**Location**: `logai/utils/`

**Responsibility**: Helper functions and constants

**Components**:
- Constants definitions
- Helper functions
- Configuration interfaces
- Type definitions

**Example**:
```python
# logai/utils/constants.py
LOGLINE = "content"
LOG_TIMESTAMPS = "timestamp"
LOG_ATTRIBUTES = "attributes"
```

### Layer 7: Data Layer

**Location**: Memory and disk

**Responsibility**: Data storage

**Components**:
- Log files on disk
- DataFrames in memory
- Cache for results
- Temporary files

## 🔗 Module Dependencies

```
┌─────────────────────┐
│     Callbacks       │
│   (User events)     │
└──────────┬──────────┘
           │
           ▼
┌──────────────────────────────┐
│  Applications                │
│  (LogClustering,             │
│   LogAnomaly, etc.)          │
└──────────┬───────────────────┘
           │
    ┌──────┴──────┬───────────────┐
    │             │               │
    ▼             ▼               ▼
┌────────┐ ┌──────────────┐ ┌────────────┐
│Loader  │ │ Preprocessor │ │ Algorithms │
└────┬───┘ └──────┬───────┘ └────┬───────┘
     │            │              │
     └────────┬───┴──────────────┘
              │
              ▼
    ┌─────────────────────┐
    │  Parser             │
    │  Vectorizer         │
    │  CategoricalEncoder │
    └─────────────────────┘
              │
              ▼
    ┌─────────────────────┐
    │  Utils & Constants  │
    └─────────────────────┘
```

## 🎯 Key Design Patterns

### 1. Strategy Pattern (Algorithms)

Different algorithms implement same interface:

```python
class ClusteringAlgorithm:
    def fit(self, X: np.ndarray) -> np.ndarray:
        raise NotImplementedError

class KMeans(ClusteringAlgorithm):
    def fit(self, X: np.ndarray) -> np.ndarray:
        # KMeans implementation
        pass

class DBSCAN(ClusteringAlgorithm):
    def fit(self, X: np.ndarray) -> np.ndarray:
        # DBSCAN implementation
        pass
```

### 2. Pipeline Pattern (Processing)

Sequential data transformation:

```python
class Pipeline:
    def __init__(self):
        self.steps = []
    
    def add_step(self, step):
        self.steps.append(step)
    
    def transform(self, data):
        for step in self.steps:
            data = step.transform(data)
        return data
```

### 3. Configuration Pattern (WorkFlowConfig)

External configuration management:

```python
config = WorkFlowConfig(
    loader_config=...,
    preprocessor_config=...,
    clustering_config=...
)
```

### 4. Callback Pattern (Dash)

Event-driven UI updates:

```python
@callback(Output(...), Input(...))
def handle_event(input_value):
    return compute_result(input_value)
```

## 📊 Interaction Diagram

```
┌─────────────────┐
│  User Browser   │
└────────┬────────┘
         │ (Click button)
         ▼
┌─────────────────────────────┐
│ Dash Callback (clustering)  │
│ - Validate input            │
│ - Build WorkFlowConfig      │
└────────┬────────────────────┘
         │ (Call execute)
         ▼
┌─────────────────────────────┐
│ LogClustering Application   │
│ - Orchestrate workflow      │
└────────┬────────────────────┘
         │ (Call pipeline steps)
         ▼
┌──────────────┬──────────────┬──────────────┐
│   Loader     │ Preprocessor │     Parser   │
│              │              │              │
└──────────────┴──────────────┴──────────────┘
         │
         ▼
┌──────────────┬──────────────┬──────────────┐
│ Vectorizer   │ Categorical  │   Clustering │
│              │   Encoder    │   Algorithm  │
└──────────────┴──────────────┴──────────────┘
         │
         ▼
┌─────────────────────────────┐
│ LogClustering (Store result)│
└────────┬────────────────────┘
         │ (Return results)
         ▼
┌─────────────────────────────┐
│ Dash Callback (return)      │
│ - Format results            │
│ - Create components         │
└────────┬────────────────────┘
         │ (Update DOM)
         ▼
┌──────────────────────────────┐
│ User Browser (see results)   │
└──────────────────────────────┘
```

## 🔀 Information Flow

### Clustering Request Flow

```
1. User Input
   └─ Select log type, file, parameters
   
2. Callback Processing
   └─ click_run() validates inputs
   └─ Builds WorkFlowConfig with:
      ├─ OpenSetDataLoaderConfig
      ├─ PreprocessorConfig
      ├─ LogParserConfig
      ├─ VectorizerConfig
      ├─ CategoricalEncoderConfig
      └─ ClusteringConfig
   
3. Application Execution
   └─ LogClustering.execute_clustering(config)
   
4. Processing Pipeline
   └─ Load data via OpenSetDataLoader
   └─ Preprocess (clean text)
   └─ Parse (extract templates)
   └─ Vectorize (TF-IDF)
   └─ Encode attributes (LabelEncoder)
   └─ Combine features
   
5. Algorithm Application
   └─ Select algorithm (KMeans/DBSCAN/BIRCH)
   └─ Fit model
   └─ Get predictions (clusters)
   
6. Result Storage
   └─ Store clusters
   └─ Store attributes
   └─ Store loglines
   
7. UI Update
   └─ Format results
   └─ Create pie chart
   └─ Create attribute dropdown
   └─ Return to callback
   
8. User Sees Results
```

## 🏢 Component Interaction Matrix

| Component | Depends On | Used By | Responsibility |
|-----------|-----------|---------|-----------------|
| Callbacks | Applications | UI | Route events |
| Applications | Pipeline, Algorithms | Callbacks | Orchestrate workflow |
| Loader | - | Applications | Load data |
| Preprocessor | - | Applications | Clean data |
| Parser | - | Applications | Parse logs |
| Vectorizer | - | Applications | Vectorize |
| Encoder | - | Applications | Encode attributes |
| Algorithms | - | Applications | Compute results |

## 📈 Scalability Considerations

### Current (Monolithic)
- Single process, single thread
- All components in memory
- Good for small-medium logs (<1GB)

### Future (Microservices)
- Separate services for each layer
- Load balancing
- Horizontal scaling
- Caching layer (Redis)
- Message queue (Kafka/RabbitMQ)

See [Microservices Guide](07-MICROSERVICES.md) for details.

## 🔐 Security Boundaries

```
┌──────────────────────────────────────────┐
│ Public API (Safe)                        │
├──────────────────────────────────────────┤
│ Input Validation Layer                   │
│ - Validate file paths                    │
│ - Validate parameters                    │
│ - Validate permissions                   │
├──────────────────────────────────────────┤
│ Processing Layers (Internal)             │
│ - Assume input is already validated      │
│ - Process data safely                    │
│ - Use secure operations                  │
├──────────────────────────────────────────┤
│ Data Layer (Protected)                   │
│ - Access control                         │
│ - Secure storage                         │
└──────────────────────────────────────────┘
```

## 📝 Next Steps

1. **Understand Module Structure** → [04-MODULE-STRUCTURE.md](04-MODULE-STRUCTURE.md)
2. **Learn API Details** → [05-API-REFERENCE.md](05-API-REFERENCE.md)
3. **See Data Flows** → [06-DATA-FLOWS.md](06-DATA-FLOWS.md)

---

**Last Updated**: December 16, 2025
**Version**: 1.0
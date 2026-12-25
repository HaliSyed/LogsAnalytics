# Microservices Architecture

Comprehensive guide to LogAI's current monolithic architecture and future microservices design.

## Table of Contents

1. [Current Architecture](#current-architecture)
2. [Microservices Vision](#microservices-vision)
3. [Service Design](#service-design)
4. [Communication Patterns](#communication-patterns)
5. [Data Management](#data-management)
6. [Deployment Strategy](#deployment-strategy)
7. [Migration Roadmap](#migration-roadmap)
8. [Operational Considerations](#operational-considerations)

---

## Current Architecture

### Monolithic Design

LogAI currently operates as a **single, tightly-coupled application**:

```
┌─────────────────────────────────────────────────────────────┐
│                    LOGAI MONOLITH                           │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              WEB UI (Dash/Bootstrap)                 │  │
│  └──────────────────────────────────────────────────────┘  │
│                           │                                 │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           CALLBACK LAYER & BUSINESS LOGIC            │  │
│  │                                                      │  │
│  │  - User input handling                              │  │
│  │  - Workflow orchestration                           │  │
│  │  - Error handling                                   │  │
│  └──────────────────────────────────────────────────────┘  │
│                           │                                 │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         PROCESSING PIPELINE                         │  │
│  │                                                      │  │
│  │  DataLoader → Preprocessor → Parser →               │  │
│  │  Vectorizer → Encoder → Analysis                    │  │
│  └──────────────────────────────────────────────────────┘  │
│                           │                                 │
│  ┌──────────────────────────────────────────────────────┐  │
│  │        ALGORITHMS & DATA STORAGE                     │  │
│  │                                                      │  │
│  │  KMeans │ DBSCAN │ BIRCH │ IsolationForest │ ...   │  │
│  │  Drain │ TF-IDF │ Word2Vec │ ...                   │  │
│  └──────────────────────────────────────────────────────┘  │
│                           │                                 │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            FILE SYSTEM & CACHE                       │  │
│  │                                                      │  │
│  │  Log files │ Temporary results │ Models             │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘

Single Process
├─ Python Runtime (single interpreter)
├─ All components share memory
└─ Synchronous request handling
```

### Monolithic Characteristics

| Aspect | Current State |
|--------|--------------|
| **Deployment** | Single binary/container |
| **Scalability** | Vertical only (more RAM/CPU) |
| **Fault Isolation** | Failure affects entire system |
| **Independent Scaling** | Not possible |
| **Technology Stack** | Fixed (Python/Flask/Dash) |
| **Development Speed** | Coupled dependencies |
| **Operational Complexity** | Simple (one process) |

### Monolithic Advantages

✅ **Simple to understand**: Single codebase
✅ **Easy debugging**: Single process to trace
✅ **Simple deployment**: One artifact to deploy
✅ **Data consistency**: Shared memory/state
✅ **Performance**: No network latency between components
✅ **Testing**: Integration tests easier

### Monolithic Limitations

❌ **Scalability**: Can't scale individual components
❌ **Fault tolerance**: Crash affects all functionality
❌ **Technology lock-in**: All services use Python
❌ **Team scaling**: Tight coupling causes conflicts
❌ **Deployment frequency**: All-or-nothing releases
❌ **Resource utilization**: Can't use different resources per service
❌ **Long-running processes**: UI freezes during processing

---

## Microservices Vision

### Future Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                 MICROSERVICES ARCHITECTURE                      │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌──────────────┐                                             │
│  │   API        │                                             │
│  │   Gateway    │ (nginx/Kong)                               │
│  └──────┬───────┘                                             │
│         │                                                     │
│    ┌────┼────┬────┬────────┬───────────┐                      │
│    │    │    │    │        │           │                      │
│    ▼    ▼    ▼    ▼        ▼           ▼                      │
│  ┌──┐┌──┐┌──┐┌──┐┌──────┐┌──────┐┌────────┐                  │
│  │UI││LL││PP││LP││Vect.││Clust.││Anom.   │                  │
│  │  ││  ││  ││  ││      ││      ││Detect  │                  │
│  │  ││  ││  ││  ││      ││      ││        │                  │
│  │  ││  ││  ││  ││      ││      ││        │                  │
│  └┬─┘└─┬┘└─┬┘└──┘└──┬───┘└───┬──┘└────┬───┘                  │
│   │    │   │        │        │        │                       │
│   │    │   │        └────┬───┴────┬───┘                       │
│   │    │   │             │        │                          │
│   │    │   │    ┌────────▼────────▼───────┐                  │
│   │    │   └───►│  Message Queue/Event    │                  │
│   │    └──────►│  Bus (RabbitMQ/Kafka)   │                  │
│   │            └────────┬────────────────┘                   │
│   │                     │                                    │
│   │  ┌──────────────────┼──────────────────┐                 │
│   │  │                  │                  │                 │
│   │  ▼                  ▼                  ▼                  │
│   │ ┌─────────┐    ┌──────────┐    ┌──────────┐             │
│   │ │ Config  │    │ Metadata │    │ Cache    │             │
│   │ │ Service │    │ Service  │    │ Layer    │             │
│   │ └─────────┘    └──────────┘    └──────────┘             │
│   │                                                          │
│   │  ┌──────────────────┐    ┌──────────────────┐           │
│   │  │  Monitoring/     │    │  Logging/        │           │
│   └─►│  Observability   │    │  Tracing         │           │
│      └──────────────────┘    └──────────────────┘           │
│                                                              │
└──────────────────────────────────────────────────────────────┘

Services:
  UI        = Web interface (continues to be Dash/Flask)
  LL        = Log Loader Service
  PP        = Preprocessing Service
  LP        = Log Parser Service
  Vect.     = Vectorization Service
  Clust.    = Clustering Service
  Anom.     = Anomaly Detection Service
```

### Microservices Characteristics

| Aspect | Microservices |
|--------|---------------|
| **Deployment** | Multiple services, independent |
| **Scalability** | Horizontal (add more instances) |
| **Fault Isolation** | Failure isolated to one service |
| **Independent Scaling** | Scale only what needs it |
| **Technology Stack** | Mixed (Python, Go, Node.js, etc.) |
| **Development Speed** | Fast (independent teams) |
| **Operational Complexity** | Higher (multiple processes) |

### Microservices Advantages

✅ **Scalability**: Scale individual services
✅ **Fault tolerance**: Graceful degradation
✅ **Technology flexibility**: Use best tool for each service
✅ **Independent deployment**: Deploy on schedule
✅ **Team autonomy**: Different teams own services
✅ **Asynchronous processing**: Event-driven pipeline
✅ **Resource efficiency**: Right-size each service

### Microservices Trade-offs

⚠️ **Complexity**: Distributed system challenges
⚠️ **Network latency**: Inter-service communication
⚠️ **Data consistency**: Eventual consistency patterns
⚠️ **Operational overhead**: Multiple processes, monitoring
⚠️ **Testing**: Integration testing more complex
⚠️ **Debugging**: Distributed tracing required

---

## Service Design

### Service Boundaries

```
┌─────────────────────────────────────────────────────────────┐
│                    Service: UI/Gateway                      │
├─────────────────────────────────────────────────────────────┤
│ Responsibility:                                             │
│ - Web interface (Dash)                                      │
│ - Route requests to backend services                        │
│ - Handle user sessions                                      │
│ - Format responses                                          │
│                                                             │
│ Technology: Python/Flask/Dash                              │
│ Scale: 1-3 instances (load balanced)                       │
│ Resources: 2GB RAM, 1 CPU per instance                     │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│            Service: Log Loader & File Manager              │
├─────────────────────────────────────────────────────────────┤
│ Responsibility:                                             │
│ - Load logs from various sources                            │
│ - Manage uploaded files                                     │
│ - Validate file formats                                     │
│ - Return LogRecord objects                                  │
│                                                             │
│ API Endpoints:                                              │
│ POST /load - Load log file                                 │
│ GET  /status - Check load status                           │
│ GET  /attributes - Get available attributes                │
│                                                             │
│ Technology: Python/FastAPI                                 │
│ Scale: 1-2 instances                                       │
│ Resources: 4GB RAM, 1-2 CPU per instance                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│            Service: Preprocessing Pipeline                  │
├─────────────────────────────────────────────────────────────┤
│ Responsibility:                                             │
│ - Clean and normalize text                                  │
│ - Remove noise                                              │
│ - Tokenize                                                  │
│                                                             │
│ API Endpoints:                                              │
│ POST /preprocess - Process logs                            │
│ GET  /status - Check process status                        │
│                                                             │
│ Technology: Python/FastAPI                                 │
│ Scale: 2-5 instances (parallel processing)                 │
│ Resources: 2GB RAM, 1 CPU per instance                     │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│         Service: Log Parsing (Drain Algorithm)              │
├─────────────────────────────────────────────────────────────┤
│ Responsibility:                                             │
│ - Extract log templates                                     │
│ - Assign template IDs                                       │
│ - Count occurrences                                         │
│                                                             │
│ API Endpoints:                                              │
│ POST /parse - Parse logs                                   │
│ GET  /templates - Get extracted templates                  │
│                                                             │
│ Technology: Python/FastAPI                                 │
│ Scale: 1-3 instances                                       │
│ Resources: 2GB RAM, 1 CPU per instance                     │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│            Service: Vectorization & Encoding                │
├─────────────────────────────────────────────────────────────┤
│ Responsibility:                                             │
│ - Convert text to vectors (TF-IDF, Word2Vec)               │
│ - Encode categorical attributes                            │
│ - Normalize features                                        │
│                                                             │
│ API Endpoints:                                              │
│ POST /vectorize - Create feature vectors                   │
│ POST /encode - Encode attributes                           │
│                                                             │
│ Technology: Python/FastAPI                                 │
│ Scale: 2-4 instances                                       │
│ Resources: 4GB RAM, 1-2 CPU per instance                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│          Service: Clustering Analysis Engine                │
├─────────────────────────────────────────────────────────────┤
│ Responsibility:                                             │
│ - Perform clustering (KMeans, DBSCAN, BIRCH)               │
│ - Generate cluster statistics                              │
│ - Assign cluster IDs                                        │
│                                                             │
│ API Endpoints:                                              │
│ POST /cluster - Perform clustering                         │
│ GET  /clusters - Get cluster assignments                   │
│ GET  /summary - Get cluster summary                        │
│                                                             │
│ Technology: Python/FastAPI                                 │
│ Scale: 1-3 instances                                       │
│ Resources: 8GB RAM, 2 CPU per instance                     │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│         Service: Anomaly Detection Engine                   │
├─────────────────────────────────────────────────────────────┤
│ Responsibility:                                             │
│ - Detect anomalies (IsolationForest, etc.)                 │
│ - Calculate anomaly scores                                  │
│ - Flag anomalous logs                                       │
│                                                             │
│ API Endpoints:                                              │
│ POST /detect - Detect anomalies                            │
│ GET  /anomalies - Get anomalous logs                       │
│ GET  /scores - Get anomaly scores                          │
│                                                             │
│ Technology: Python/FastAPI                                 │
│ Scale: 1-2 instances                                       │
│ Resources: 4GB RAM, 1-2 CPU per instance                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│            Service: Metadata & Config Manager               │
├─────────────────────────────────────────────────────────────┤
│ Responsibility:                                             │
│ - Store workflow configurations                             │
│ - Cache metadata                                            │
│ - Manage service discovery                                  │
│                                                             │
│ API Endpoints:                                              │
│ POST /config - Save configuration                          │
│ GET  /config/:id - Get configuration                       │
│ GET  /services - List available services                   │
│                                                             │
│ Technology: Node.js/Express + MongoDB                      │
│ Scale: 1-2 instances                                       │
│ Resources: 1GB RAM, 0.5 CPU per instance                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│          Service: Caching & Data Store                      │
├─────────────────────────────────────────────────────────────┤
│ Responsibility:                                             │
│ - Cache intermediate results                                │
│ - Store vectorized data                                     │
│ - Cache clustering results                                  │
│                                                             │
│ Components:                                                 │
│ - Redis: In-memory cache                                   │
│ - MinIO: Object storage                                    │
│ - PostgreSQL: Metadata DB                                  │
│                                                             │
│ Resources: 8GB RAM, 2 CPU (Redis), 4GB (MinIO)            │
└─────────────────────────────────────────────────────────────┘
```

### Service API Specifications

#### Log Loader Service

```python
# POST /api/v1/load
Request:
{
    "filepath": "/data/BGL.log",
    "dataset_name": "BGL",
    "sample_size": 10000
}

Response (202 Accepted):
{
    "job_id": "load_12345",
    "status": "processing",
    "location": "/api/v1/load/load_12345"
}

# GET /api/v1/load/:job_id
Response (200 OK):
{
    "job_id": "load_12345",
    "status": "completed",
    "data": {
        "num_logs": 10000,
        "columns": ["logline", "Code1", "Code2"],
        "attributes": ["Code1", "Code2"],
        "timestamp_range": ["2025-12-01", "2025-12-31"],
        "storage_key": "s3://bucket/load_12345"
    }
}
```

#### Preprocessing Service

```python
# POST /api/v1/preprocess
Request:
{
    "data_key": "s3://bucket/load_12345",
    "config": {
        "lowercase": true,
        "remove_special_chars": true
    }
}

Response (202 Accepted):
{
    "job_id": "preprocess_12345",
    "status": "processing",
    "location": "/api/v1/preprocess/preprocess_12345"
}

# GET /api/v1/preprocess/:job_id
Response (200 OK):
{
    "job_id": "preprocess_12345",
    "status": "completed",
    "data": {
        "storage_key": "s3://bucket/preprocess_12345",
        "num_logs": 10000,
        "processing_time": 5.2
    }
}
```

#### Clustering Service

```python
# POST /api/v1/cluster
Request:
{
    "vectors_key": "s3://bucket/vectors_12345",
    "attributes_key": "s3://bucket/attributes_12345",
    "config": {
        "algo_name": "kmeans",
        "algo_params": {
            "n_clusters": 10
        }
    }
}

Response (202 Accepted):
{
    "job_id": "cluster_12345",
    "status": "processing"
}

# GET /api/v1/cluster/:job_id
Response (200 OK):
{
    "job_id": "cluster_12345",
    "status": "completed",
    "results": {
        "cluster_ids": "s3://bucket/clusters_12345",
        "summary": {
            "cluster_0": 5000,
            "cluster_1": 3000,
            ...
        },
        "silhouette_score": 0.65
    }
}
```

---

## Communication Patterns

### Synchronous (REST API)

**Use Case**: Quick operations, need immediate response

```
UI Service
    │
    ├─ HTTP POST /api/v1/preprocess
    │
    └─► Preprocessing Service (FastAPI)
            │
            ├─ Process request
            │
            └─► Return 202 (Accepted)
                 with job_id
```

**Pros**: Simple, easy to debug
**Cons**: Blocking, doesn't scale for long operations

### Asynchronous (Message Queue)

**Use Case**: Long-running operations

```
UI Service
    │
    ├─ HTTP POST /api/v1/cluster
    │   with config
    │
    └─► API Gateway
            │
            ├─ Create job_id
            │
            ├─ Publish to RabbitMQ:
            │  {
            │    "job_id": "cluster_12345",
            │    "vectors_key": "...",
            │    "config": {...}
            │  }
            │
            └─► Return 202 (Accepted)

RabbitMQ (Message Broker)
    │
    ├─ Topic: clustering.jobs
    │
    └─► Clustering Service
            │
            ├─ Consume message
            │
            ├─ Download vectors from S3
            │
            ├─ Perform clustering
            │
            ├─ Upload results to S3
            │
            └─ Publish to RabbitMQ:
               {
                 "job_id": "cluster_12345",
                 "status": "completed",
                 "results_key": "..."
               }

Results Topic
    │
    └─► Cache Service (Redis)
            │
            └─ Store results
               (expiry: 24 hours)

UI Service (polling)
    │
    ├─ GET /api/v1/cluster/cluster_12345
    │
    └─► Cache Service
            │
            └─ Return cached results
```

### Event-Driven Pipeline

**Use Case**: Complete workflow orchestration

```
User starts workflow
    │
    ├─ Event: LogLoadStarted
    │  └─► Log Loader Service
    │      ├─ Load logs
    │      └─ Emit: LogsLoaded(data_key)
    │
    ├─ Event: LogsLoaded
    │  └─► Preprocessing Service
    │      ├─ Preprocess
    │      └─ Emit: LogsPreprocessed(data_key)
    │
    ├─ Event: LogsPreprocessed
    │  └─► Log Parser Service
    │      ├─ Parse logs
    │      └─ Emit: LogsParsed(data_key)
    │
    ├─ Event: LogsParsed
    │  └─► Vectorization Service
    │      ├─ Vectorize
    │      └─ Emit: LogsVectorized(vectors_key)
    │
    ├─ Event: LogsVectorized
    │  └─► Clustering Service
    │      ├─ Cluster
    │      └─ Emit: ClusteringCompleted(results_key)
    │
    └─ Event: ClusteringCompleted
       └─► UI Service
           ├─ Retrieve results
           └─ Display to user
```

**Messaging Framework**: RabbitMQ or Kafka

```yaml
# RabbitMQ Topic Exchange: logai.events

Topics:
  - logai.events.load
  - logai.events.preprocess
  - logai.events.parse
  - logai.events.vectorize
  - logai.events.cluster
  - logai.events.anomaly
  - logai.events.complete
  - logai.events.error
```

---

## Data Management

### Data Flow Across Services

```
┌─────────────────────────────────────────────────────┐
│            Distributed Data Management              │
├─────────────────────────────────────────────────────┤
│                                                     │
│  S3/MinIO (Object Storage)                         │
│  ├─ Raw log files                                  │
│  ├─ Preprocessed logs                              │
│  ├─ Parsed templates                               │
│  ├─ Vectorized features                            │
│  ├─ Clustering results                             │
│  └─ Model artifacts                                │
│                                                     │
│  PostgreSQL (Relational DB)                        │
│  ├─ Job metadata                                   │
│  ├─ Configuration history                          │
│  ├─ User sessions                                  │
│  └─ Audit logs                                     │
│                                                     │
│  Redis (Cache Layer)                               │
│  ├─ Recent results (TTL: 24h)                      │
│  ├─ Configuration cache                            │
│  ├─ Job status                                     │
│  └─ User session cache                             │
│                                                     │
│  Elasticsearch (Log Aggregation)                   │
│  ├─ Service logs                                   │
│  ├─ Error logs                                     │
│  ├─ Audit trail                                    │
│  └─ Performance metrics                            │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### Data Consistency Strategy

```
Consistency Model: Eventual Consistency

Timeline:
T0: User requests clustering
    └─ Write job_metadata to PostgreSQL (ACID)

T1: Log Loader service loads data
    └─ Write logs to S3
    └─ Update job status: "preprocessing"

T2: Preprocessing service processes
    └─ Write preprocessed logs to S3
    └─ Update job status: "parsing"

T3: Parser service extracts templates
    └─ Write templates to S3
    └─ Update job status: "vectorizing"

T4: Vectorization service creates features
    └─ Write vectors to S3
    └─ Update job status: "clustering"

T5: Clustering service runs algorithm
    └─ Write cluster assignments to S3
    └─ Update job status: "completed"
    └─ Cache results in Redis

T6: UI queries for results
    └─ Fetch from Cache (fast, may be stale)
    └─ If cache miss, fetch from S3 + re-cache

Benefits:
✅ No distributed transactions needed
✅ Services work independently
✅ Data eventually consistent
✅ Scales horizontally

Trade-off:
⚠️ Temporary inconsistency possible
⚠️ Cache invalidation complexity
```

### Data Isolation

```
Services share NO memory
Services have SEPARATE databases (Database per service pattern)

Log Loader Service
└─ PostgreSQL table: loaded_logs

Preprocessing Service
└─ PostgreSQL table: preprocessing_jobs

Parser Service
└─ PostgreSQL table: parsing_jobs

Clustering Service
└─ PostgreSQL table: clustering_jobs

Shared Resources (read-only access):
├─ S3: Object storage (immutable data)
├─ Redis: Cache (can be dropped/recreated)
└─ Elasticsearch: Logs (time-series, append-only)

Benefits:
✅ Independent scaling
✅ Service autonomy
✅ Reduced coupling

Trade-offs:
⚠️ Data duplication
⚠️ Eventual consistency
⚠️ Complex queries across services
```

---

## Deployment Strategy

### Containerization

```dockerfile
# Log Loader Service
# Dockerfile.log-loader

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY logai/ logai/
COPY logai/services/log_loader/ logai/services/log_loader/

ENV SERVICE_NAME=log-loader
ENV SERVICE_PORT=8001
ENV LOG_LEVEL=INFO

EXPOSE 8001

CMD ["python", "-m", "uvicorn", \
     "logai.services.log_loader.app:app", \
     "--host", "0.0.0.0", \
     "--port", "8001"]
```

### Kubernetes Deployment

```yaml
# kubernetes/log-loader-deployment.yaml

apiVersion: apps/v1
kind: Deployment
metadata:
  name: log-loader
  namespace: logai
spec:
  replicas: 2
  selector:
    matchLabels:
      app: log-loader
  template:
    metadata:
      labels:
        app: log-loader
    spec:
      containers:
      - name: log-loader
        image: logai/log-loader:1.0.0
        ports:
        - containerPort: 8001
        resources:
          requests:
            memory: "4Gi"
            cpu: "1"
          limits:
            memory: "6Gi"
            cpu: "2"
        env:
        - name: RABBITMQ_HOST
          valueFrom:
            configMapKeyRef:
              name: logai-config
              key: rabbitmq-host
        - name: S3_BUCKET
          valueFrom:
            secretKeyRef:
              name: logai-secrets
              key: s3-bucket
        livenessProbe:
          httpGet:
            path: /health
            port: 8001
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /ready
            port: 8001
          initialDelaySeconds: 5
          periodSeconds: 10

---
apiVersion: v1
kind: Service
metadata:
  name: log-loader
  namespace: logai
spec:
  selector:
    app: log-loader
  ports:
  - protocol: TCP
    port: 8001
    targetPort: 8001
  type: ClusterIP
```

### Docker Compose (Development)

```yaml
# docker-compose.yml

version: '3.8'

services:
  rabbitmq:
    image: rabbitmq:3.12-management
    ports:
      - "5672:5672"
      - "15672:15672"
    environment:
      RABBITMQ_DEFAULT_USER: guest
      RABBITMQ_DEFAULT_PASS: guest
    healthcheck:
      test: rabbitmq-diagnostics -q ping
      interval: 30s
      timeout: 10s
      retries: 5

  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: logai
      POSTGRES_USER: logai
      POSTGRES_PASSWORD: secret
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U logai"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  minio:
    image: minio/minio
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data
    command: server /data --console-address ":9001"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9000/minio/health/live"]
      interval: 30s
      timeout: 20s
      retries: 3

  log-loader:
    build:
      context: .
      dockerfile: Dockerfile.log-loader
    environment:
      RABBITMQ_HOST: rabbitmq
      POSTGRES_HOST: postgres
      REDIS_HOST: redis
      S3_ENDPOINT: minio:9000
    ports:
      - "8001:8001"
    depends_on:
      rabbitmq:
        condition: service_healthy
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
      minio:
        condition: service_healthy

  preprocessing:
    build:
      context: .
      dockerfile: Dockerfile.preprocessing
    environment:
      RABBITMQ_HOST: rabbitmq
      POSTGRES_HOST: postgres
      S3_ENDPOINT: minio:9000
    ports:
      - "8002:8002"
    depends_on:
      - rabbitmq
      - postgres
      - minio

  # ... other services ...

  ui:
    build:
      context: .
      dockerfile: Dockerfile.ui
    environment:
      LOG_LOADER_URL: http://log-loader:8001
      PREPROCESSING_URL: http://preprocessing:8002
      # ... other service URLs ...
    ports:
      - "8050:8050"
    depends_on:
      - log-loader
      - preprocessing
      # ... other services ...

volumes:
  postgres_data:
  minio_data:
```

---

## Migration Roadmap

### Phase 1: Preparation (Months 1-2)

**Goals**: Foundation for microservices

```
Week 1-2: Analysis
├─ Map current components to services
├─ Define service boundaries
├─ Design API contracts
└─ Identify data dependencies

Week 3-4: Infrastructure Setup
├─ Set up Kubernetes cluster
├─ Configure RabbitMQ/Kafka
├─ Set up S3/MinIO
├─ Set up PostgreSQL
└─ Set up Redis

Week 5-8: Developer Tooling
├─ Create base service template
├─ Set up CI/CD pipeline
├─ Create deployment scripts
└─ Set up monitoring/observability
```

**Deliverables**:
- ✅ Service architecture document
- ✅ API specifications
- ✅ Infrastructure running
- ✅ CI/CD pipeline

### Phase 2: Core Services (Months 3-5)

**Goals**: Extract first batch of services

```
Sprint 1-2: Log Loader Service
├─ Create FastAPI service
├─ Implement data loading logic
├─ Add REST API endpoints
├─ Write integration tests
└─ Deploy to dev environment

Sprint 3-4: Preprocessing Service
├─ Extract preprocessing logic
├─ Create FastAPI service
├─ Implement message queue integration
├─ Add health checks
└─ Deploy to dev environment

Sprint 5-6: Log Parser Service
├─ Extract Drain algorithm
├─ Create FastAPI service
├─ Implement caching
├─ Add monitoring
└─ Deploy to dev environment
```

**Deliverables**:
- ✅ 3 standalone services
- ✅ Message queue integration
- ✅ Health checks & monitoring
- ✅ Integration tests

### Phase 3: Processing Services (Months 6-8)

**Goals**: Extract analysis/ML services

```
Sprint 7-8: Vectorization Service
├─ Extract vectorization logic
├─ Create FastAPI service
├─ Optimize vector operations
└─ Deploy

Sprint 9-10: Clustering Service
├─ Extract clustering algorithms
├─ Create FastAPI service
├─ Add multiple algorithm support
└─ Deploy

Sprint 11-12: Anomaly Detection Service
├─ Extract anomaly detection logic
├─ Create FastAPI service
├─ Add model management
└─ Deploy
```

**Deliverables**:
- ✅ All core services extracted
- ✅ Event-driven pipeline
- ✅ Auto-scaling configured

### Phase 4: API Gateway & UI (Months 9-10)

**Goals**: Route traffic through API gateway

```
Sprint 13-14: API Gateway
├─ Set up Kong or nginx
├─ Configure routing rules
├─ Add authentication/authorization
├─ Add rate limiting
└─ Deploy

Sprint 15-16: UI Service
├─ Update Dash to consume APIs
├─ Remove direct service calls
├─ Add job polling
├─ Add error handling
└─ Deploy
```

**Deliverables**:
- ✅ API Gateway operational
- ✅ UI using microservices
- ✅ Load balancing configured

### Phase 5: Optimization & Production (Months 11-12)

**Goals**: Production-ready deployment

```
Sprint 17-18: Monitoring & Observability
├─ Set up Prometheus/Grafana
├─ Implement distributed tracing
├─ Set up ELK stack
├─ Create dashboards
└─ Set up alerting

Sprint 19-20: Performance Tuning
├─ Profile services
├─ Optimize database queries
├─ Configure caching strategies
├─ Load testing
└─ Tune Kubernetes resources

Sprint 21-22: Documentation & Training
├─ Complete API documentation
├─ Create runbooks
├─ Train operations team
├─ Document deployment process
└─ Complete runbooks
```

**Deliverables**:
- ✅ Full observability
- ✅ Performance optimized
- ✅ Production ready
- ✅ Team trained

### Migration Timeline

```
Month    1    2    3    4    5    6    7    8    9   10   11   12
        |____|____|____|____|____|____|____|____|____|____|____|____|
Phase1:  ████████
Phase2:           ████████████
Phase3:                          ████████████
Phase4:                                          ████████
Phase5:                                                    ████████████
Parallel:████████████████████████████████████████████████████████████

Milestones:
- Month 2: Infrastructure ready
- Month 5: Core services deployed
- Month 8: All services deployed
- Month 10: API Gateway operational
- Month 12: Production ready
```

---

## Operational Considerations

### Monitoring & Observability

```yaml
# prometheus-config.yaml

global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'log-loader'
    static_configs:
      - targets: ['log-loader:8001']
    metrics_path: '/metrics'

  - job_name: 'preprocessing'
    static_configs:
      - targets: ['preprocessing:8002']

  - job_name: 'log-parser'
    static_configs:
      - targets: ['log-parser:8003']

  # ... other services ...

alerting:
  alertmanagers:
    - static_configs:
        - targets: ['alertmanager:9093']

rule_files:
  - 'alert_rules.yml'
```

### Key Metrics to Monitor

```
Service Health:
├─ HTTP response time (p50, p95, p99)
├─ Error rate (5xx responses)
├─ Availability (uptime %)
└─ Service dependencies (health checks)

Business Metrics:
├─ Jobs completed
├─ Average job duration
├─ Clustering accuracy
└─ User satisfaction

Infrastructure:
├─ CPU usage per service
├─ Memory usage per service
├─ Disk space (S3, PostgreSQL)
├─ Network I/O
└─ Database connection pool
```

### Failure Handling

```
Failure Scenario: Log Loader Service Down
├─ Alert: log-loader health check failed
├─ Impact: Cannot load new logs
├─ Auto-recovery: Kubernetes restarts pod
├─ Manual intervention:
│  ├─ Check pod logs
│  ├─ Check database connection
│  ├─ Check S3 connectivity
│  └─ Restart if needed
└─ Mitigation:
   ├─ Run previous results from cache
   └─ Notify user of unavailability

Failure Scenario: RabbitMQ Down
├─ Alert: Message queue unavailable
├─ Impact: Async jobs cannot proceed
├─ Auto-recovery: Restart RabbitMQ
├─ Queue handling:
│  ├─ Messages persist in queue
│  ├─ Reprocess on recovery
│  └─ Monitor queue depth
└─ Mitigation:
   ├─ Set up RabbitMQ cluster (HA)
   └─ Configure message persistence

Failure Scenario: S3 Unavailable
├─ Alert: Object storage unavailable
├─ Impact: Cannot read/write data
├─ Recovery:
│  ├─ Switch to backup storage
│  ├─ Use local cache
│  └─ Queue operations
└─ Mitigation:
   ├─ Set up S3 replication
   ├─ Use CloudFront CDN
   └─ Implement retry logic
```

### Logging Strategy

```python
# Structured logging across all services

from pythonjsonlogger import jsonlogger
import logging

handler = logging.FileHandler('app.log')
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)
logger = logging.getLogger()
logger.addHandler(handler)

# Log entry
logger.info("Job started", extra={
    "job_id": "cluster_12345",
    "service": "clustering",
    "user_id": "user_001",
    "request_id": "req_xyz",
    "timestamp": "2025-12-16T10:00:00Z"
})

# Aggregated in Elasticsearch
# Query in Kibana
# Alert on errors
```

### Distributed Tracing

```python
# Using OpenTelemetry

from opentelemetry import trace
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.trace import TracerProvider

jaeger_exporter = JaegerExporter(agent_host_name="jaeger", agent_port=6831)
trace.set_tracer_provider(TracerProvider(resource=...))
tracer = trace.get_tracer(__name__)

# Trace a request across services
with tracer.start_as_current_span("process_clustering") as span:
    span.set_attribute("job_id", "cluster_12345")
    span.set_attribute("num_logs", 10000)
    
    # Call other services
    with tracer.start_as_current_span("load_data"):
        result = load_data()
    
    with tracer.start_as_current_span("preprocess"):
        result = preprocess(result)
    
    with tracer.start_as_current_span("cluster"):
        result = cluster(result)

# Visualize in Jaeger UI
# Identify bottlenecks
# Trace errors across services
```

---

## Comparison: Monolith vs Microservices

### Development Experience

```
MONOLITH
├─ Change → Test locally → Deploy all
├─ Debugging: Single process, straightforward
├─ Testing: Integration tests sufficient
├─ Dependency hell: Shared dependencies
└─ Deploy frequency: Low (all-or-nothing)

MICROSERVICES
├─ Change → Test service → Deploy service
├─ Debugging: Distributed tracing required
├─ Testing: Unit + integration + E2E
├─ Dependency management: Per-service
└─ Deploy frequency: High (independent)
```

### Operational Complexity

```
MONOLITH
├─ Docker image: ~2GB
├─ Deployment: Single container
├─ Monitoring: Single application
├─ Scaling: Vertical (bigger machine)
├─ Failure: Entire app down
└─ Infrastructure: Simple

MICROSERVICES
├─ Docker images: Multiple small images
├─ Deployment: Multiple containers/pods
├─ Monitoring: Many services, many metrics
├─ Scaling: Horizontal (more instances)
├─ Failure: Isolated, graceful degradation
└─ Infrastructure: Complex, orchestration needed
```

### Performance & Cost

```
MONOLITH
├─ Memory: Single large process (~4GB)
├─ CPU: Shared across all components
├─ Startup: Single startup overhead
├─ Latency: No network overhead
└─ Cost: Moderate (single server)

MICROSERVICES
├─ Memory: Multiple processes (~2GB each)
├─ CPU: Right-sized per service
├─ Startup: Multiple startups (parallel)
├─ Latency: Network overhead between services
└─ Cost: Higher (more servers/containers)
```

---

## Recommendation

### When to Migrate to Microservices

**Migrate if**:
- ✅ App has grown significantly (10K+ LOC)
- ✅ Multiple teams working on different features
- ✅ Need independent scaling for specific components
- ✅ Want faster deployment cycles
- ✅ Need fault isolation

**Stay Monolithic if**:
- ❌ App is < 5K LOC
- ❌ Single team
- ✅ Simple deployment sufficient
- ✅ Performance acceptable
- ✅ No scaling bottlenecks

### Current Recommendation for LogAI

**Status**: Ready for microservices migration

**Rationale**:
- ✅ Large codebase (multiple modules)
- ✅ Multiple distinct functions (load, parse, vectorize, cluster, etc.)
- ✅ Long-running processes (needs async)
- ✅ Potential for team scaling
- ✅ Clear service boundaries

**Suggested Path**:
1. Start with Phase 1 (infrastructure)
2. Extract 1-2 services (Log Loader)
3. Validate approach, learn
4. Continue with remaining services
5. Full migration by end of year

**Estimated Effort**: 12 months, 2-3 developers

---

## Resources

### Microservices Patterns
- Building Microservices (Sam Newman)
- Microservices Architecture (nginx.com)
- Pattern: Database per Service (microservices.io)

### Technologies
- RabbitMQ: Message queuing
- Kafka: Event streaming
- Kong/nginx: API Gateway
- Kubernetes: Container orchestration
- Prometheus: Monitoring
- ELK Stack: Logging

### Tools
- Docker: Containerization
- docker-compose: Local development
- Kubernetes: Production orchestration
- Helm: Kubernetes package manager
- ArgoCD: GitOps deployment

---

**See also**:
- [System Architecture](03-SYSTEM-ARCHITECTURE.md)
- [Data Flows](06-DATA-FLOWS.md)
- [Deployment Guide](DEPLOYMENT.md) (future)

---

**Last Updated**: December 16, 2025
**Architecture Version**: 2.0.0 (Proposed Microservices)
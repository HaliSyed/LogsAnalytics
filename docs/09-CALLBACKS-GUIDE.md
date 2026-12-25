# Callbacks Guide

Complete guide to implementing Dash callbacks for LogAI UI interactions.

## Table of Contents

1. [Callbacks Overview](#callbacks-overview)
2. [Basic Callback Patterns](#basic-callback-patterns)
3. [Advanced Callback Techniques](#advanced-callback-techniques)
4. [State Management](#state-management)
5. [Error Handling](#error-handling)
6. [Performance Optimization](#performance-optimization)
7. [Common Use Cases](#common-use-cases)
8. [Debugging Callbacks](#debugging-callbacks)
9. [Best Practices](#best-practices)
10. [Complete Examples](#complete-examples)

---

## Callbacks Overview

### What are Callbacks?

Callbacks are Python functions that automatically execute whenever an input component's property changes.

```python
# Callback Structure
@app.callback(
    Output('component_id', 'property'),  # What to update
    Input('component_id', 'property')     # When to update (trigger)
)
def callback_function(input_value):
    # Process input
    # Return output
    return result
```

### Callback Types

```
┌─────────────────────────────────────────────────────┐
│              CALLBACK TYPES                         │
├─────────────────────────────────────────────────────┤
│                                                     │
│  1. Simple Callbacks                               │
│     └─ One Input → One Output                      │
│                                                     │
│  2. Multiple Inputs                                │
│     └─ Many Inputs → One Output                    │
│                                                     │
│  3. Multiple Outputs                               │
│     └─ One/Many Inputs → Multiple Outputs          │
│                                                     │
│  4. Chained Callbacks                              │
│     └─ Output of one = Input of another            │
│                                                     │
│  5. Pattern-Matching Callbacks                     │
│     └─ Dynamic components with pattern matching    │
│                                                     │
│  6. Long-Running Callbacks                         │
│     └─ Background processing with progress        │
│                                                     │
│  7. Context-Based Callbacks                        │
│     └─ Access global context and session data      │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### Callback Flow in LogAI

```
User Action
    │
    ├─ Click "Run Clustering" button
    │
    ▼
Browser Event
    │
    ├─ Button n_clicks property changes
    │
    ▼
Dash Detects Change
    │
    ├─ Identifies matching callbacks
    │
    ▼
Execute Callback
    │
    ├─ 1. Extract Input values
    ├─ 2. Process with LogAI
    ├─ 3. Format results
    ├─ 4. Return Output values
    │
    ▼
Update Components
    │
    ├─ Update Graph
    ├─ Update Table
    ├─ Update Status message
    │
    ▼
Browser Re-renders
    │
    ├─ Display new UI state
    │
    ▼
User Sees Results
```

---

## Basic Callback Patterns

### Pattern 1: Simple Input-Output

**Use Case**: Update single output from single input

```python
import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Slider(
        id='cluster-slider',
        min=2,
        max=20,
        step=1,
        value=10,
        marks={i: str(i) for i in range(2, 21)}
    ),
    dcc.Graph(id='cluster-output')
])

@app.callback(
    Output('cluster-output', 'figure'),
    Input('cluster-slider', 'value')
)
def update_cluster_graph(n_clusters):
    """Update clustering visualization based on slider value."""
    # Run clustering with n_clusters
    config = WorkFlowConfig(
        clustering_config=ClusteringConfig(
            algo_name='kmeans',
            algo_params={'n_clusters': n_clusters}
        )
    )
    
    clustering = Clustering()
    clustering.execute_clustering(config)
    
    # Create visualization
    fig = go.Figure()
    # ... add traces ...
    return fig

if __name__ == '__main__':
    app.run_server(debug=True)
```

**Key Points**:
- ✅ Single `Input` triggers execution
- ✅ Single `Output` returns result
- ✅ Function receives input value as argument
- ✅ Automatic re-execution on input change

### Pattern 2: Multiple Inputs

**Use Case**: Combine multiple user selections

```python
import dash
from dash import dcc, html, Input, Output, State
import pandas as pd

app = dash.Dash(__name__)

app.layout = html.Div([
    html.Div([
        html.Label('Select Dataset:'),
        dcc.Dropdown(
            id='dataset-dropdown',
            options=[
                {'label': 'BGL', 'value': 'BGL'},
                {'label': 'HDFS', 'value': 'HDFS'},
                {'label': 'Thunder', 'value': 'Thunder'}
            ],
            value='BGL'
        )
    ]),
    
    html.Div([
        html.Label('Select Algorithm:'),
        dcc.Dropdown(
            id='algo-dropdown',
            options=[
                {'label': 'KMeans', 'value': 'kmeans'},
                {'label': 'DBSCAN', 'value': 'dbscan'},
                {'label': 'BIRCH', 'value': 'birch'}
            ],
            value='kmeans'
        )
    ]),
    
    html.Button('Run Analysis', id='run-button'),
    html.Div(id='results-table')
])

@app.callback(
    Output('results-table', 'children'),
    Input('run-button', 'n_clicks'),
    [
        State('dataset-dropdown', 'value'),
        State('algo-dropdown', 'value')
    ],
    prevent_initial_call=True
)
def run_analysis(n_clicks, dataset, algorithm):
    """Run analysis with selected dataset and algorithm."""
    if n_clicks is None or n_clicks == 0:
        return "Click 'Run Analysis' to start"
    
    # Build configuration
    config = WorkFlowConfig(
        open_set_data_loader_config=OpenSetDataLoaderConfig(
            filepath=f'/data/{dataset}.log',
            dataset_name=dataset
        ),
        clustering_config=ClusteringConfig(
            algo_name=algorithm,
            algo_params={'n_clusters': 10}
        )
    )
    
    # Execute
    clustering = Clustering()
    clustering.execute_clustering(config)
    
    # Create results table
    results_df = clustering.get_cluster_summary()
    
    return html.Table([
        html.Thead(
            html.Tr([
                html.Th(col) for col in results_df.columns
            ])
        ),
        html.Tbody([
            html.Tr([
                html.Td(results_df.iloc[i][col])
                for col in results_df.columns
            ])
            for i in range(len(results_df))
        ])
    ])

if __name__ == '__main__':
    app.run_server(debug=True)
```

**Key Points**:
- ✅ Single `Input` (button click) triggers callback
- ✅ Multiple `State` components for current values
- ✅ `prevent_initial_call=True` prevents execution at startup
- ✅ Function receives input and state values

### Pattern 3: Multiple Outputs

**Use Case**: Update multiple components from one callback

```python
import dash
from dash import dcc, html, Input, Output
from dash.exceptions import PreventInitialCallback

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Dropdown(
        id='cluster-algo',
        options=[
            {'label': 'KMeans', 'value': 'kmeans'},
            {'label': 'DBSCAN', 'value': 'dbscan'},
            {'label': 'BIRCH', 'value': 'birch'}
        ],
        value='kmeans'
    ),
    
    dcc.Graph(id='cluster-graph'),
    html.Div(id='summary-text'),
    dcc.Graph(id='distribution-graph'),
    html.Div(id='metrics-text')
])

@app.callback(
    [
        Output('cluster-graph', 'figure'),
        Output('summary-text', 'children'),
        Output('distribution-graph', 'figure'),
        Output('metrics-text', 'children')
    ],
    Input('cluster-algo', 'value')
)
def update_all_outputs(algo):
    """Update all outputs based on clustering algorithm selection."""
    # Run clustering
    config = WorkFlowConfig(
        clustering_config=ClusteringConfig(
            algo_name=algo,
            algo_params=get_default_params(algo)
        )
    )
    
    clustering = Clustering()
    clustering.execute_clustering(config)
    
    # Create outputs
    cluster_fig = create_cluster_visualization(clustering)
    summary_text = create_summary(clustering)
    dist_fig = create_distribution_chart(clustering)
    metrics_text = create_metrics(clustering)
    
    return cluster_fig, summary_text, dist_fig, metrics_text

def get_default_params(algo):
    """Get default parameters for algorithm."""
    defaults = {
        'kmeans': {'n_clusters': 10},
        'dbscan': {'eps': 0.5, 'min_samples': 5},
        'birch': {'n_clusters': 10}
    }
    return defaults.get(algo, {})

if __name__ == '__main__':
    app.run_server(debug=True)
```

**Key Points**:
- ✅ Multiple outputs in list `[Output1, Output2, ...]`
- ✅ Callback returns tuple of values
- ✅ Order matters: return values must match output order
- ✅ Single callback reduces redundant processing

### Pattern 4: Chained Callbacks

**Use Case**: Output of one callback becomes input of another

```python
import dash
from dash import dcc, html, Input, Output

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Slider(
        id='sample-size-slider',
        min=1000,
        max=100000,
        step=1000,
        value=10000
    ),
    
    html.Div(id='load-status'),
    html.Div(id='clustering-status'),
    dcc.Graph(id='results-graph')
])

# Callback 1: Load data based on sample size
@app.callback(
    Output('load-status', 'children'),
    Input('sample-size-slider', 'value')
)
def load_data(sample_size):
    """Load log data."""
    config = OpenSetDataLoaderConfig(
        filepath='/data/BGL.log',
        dataset_name='BGL',
        sample_size=sample_size
    )
    
    loader = OpenSetDataLoader(config)
    logrecord = loader.load_data()
    
    return f"Loaded {len(logrecord)} logs"

# Callback 2: Run clustering (triggered by load completion)
@app.callback(
    [
        Output('clustering-status', 'children'),
        Output('results-graph', 'figure')
    ],
    Input('load-status', 'children')
)
def run_clustering(load_message):
    """Run clustering after data is loaded."""
    # Parse message to get sample size
    # Run clustering
    clustering = Clustering()
    clustering.execute_clustering(config)
    
    status = "Clustering complete!"
    figure = create_results_graph(clustering)
    
    return status, figure
```

**Key Points**:
- ✅ Output of Callback 1 is Input to Callback 2
- ✅ Callbacks execute in dependency order
- ✅ Reduces coupling between components
- ✅ Each callback has single responsibility

---

## Advanced Callback Techniques

### Pattern 5: Pattern-Matching Callbacks

**Use Case**: Dynamic components created at runtime

```python
import dash
from dash import dcc, html, Input, Output, ALL
import json

app = dash.Dash(__name__)

app.layout = html.Div([
    html.Button('Add Analysis', id='add-analysis-button'),
    html.Div(id='analyses-container'),
    html.Div(id='results-container')
])

@app.callback(
    Output('analyses-container', 'children'),
    Input('add-analysis-button', 'n_clicks'),
    prevent_initial_call=True
)
def add_analysis_panel(n_clicks):
    """Add new analysis panel dynamically."""
    if n_clicks is None:
        return []
    
    # Create multiple analysis panels
    panels = []
    for i in range(n_clicks):
        panel = html.Div([
            html.H4(f'Analysis {i+1}'),
            dcc.Dropdown(
                id={'type': 'algo-dropdown', 'index': i},
                options=[
                    {'label': 'KMeans', 'value': 'kmeans'},
                    {'label': 'DBSCAN', 'value': 'dbscan'}
                ],
                value='kmeans'
            ),
            html.Button(
                'Run',
                id={'type': 'run-button', 'index': i}
            ),
            html.Div(
                id={'type': 'results-div', 'index': i}
            )
        ], style={'border': '1px solid #ccc', 'padding': '10px'})
        panels.append(panel)
    
    return panels

@app.callback(
    Output({'type': 'results-div', 'index': ALL}, 'children'),
    Input({'type': 'run-button', 'index': ALL}, 'n_clicks'),
    [State({'type': 'algo-dropdown', 'index': ALL}, 'value')],
    prevent_initial_call=True
)
def run_multiple_analyses(run_clicks, algorithms):
    """Run clustering for multiple dynamic panels."""
    results = []
    
    for i, (algo, n_click) in enumerate(zip(algorithms, run_clicks)):
        if n_click is None or n_click == 0:
            results.append("Not started")
            continue
        
        # Run clustering with algorithm
        config = WorkFlowConfig(
            clustering_config=ClusteringConfig(
                algo_name=algo,
                algo_params={'n_clusters': 10}
            )
        )
        
        clustering = Clustering()
        clustering.execute_clustering(config)
        
        summary = clustering.get_cluster_summary()
        result_text = f"Clusters: {len(set(clustering.clusters))}"
        results.append(result_text)
    
    return results
```

**Key Points**:
- ✅ `ALL` wildcard matches all components with same pattern
- ✅ Dynamic ID structure: `{'type': 'name', 'index': value}`
- ✅ Useful for variable number of components
- ✅ Powerful for scalable UIs

### Pattern 6: Long-Running Callbacks with Progress

**Use Case**: Background processing with progress updates

```python
import dash
from dash import dcc, html, Input, Output, State, clientside_callback
import time
from datetime import datetime

app = dash.Dash(__name__)

app.layout = html.Div([
    html.Button('Start Long Process', id='start-button'),
    
    dcc.Store(id='process-store', data={'status': 'idle'}),
    
    html.Div([
        html.Progress(id='progress-bar', value=0, max=100),
        html.Div(id='progress-text')
    ]),
    
    html.Div(id='results-container')
])

@app.callback(
    Output('process-store', 'data'),
    Input('start-button', 'n_clicks'),
    prevent_initial_call=True
)
def start_long_process(n_clicks):
    """Start background process."""
    if n_clicks is None:
        return {'status': 'idle'}
    
    # Simulate long-running clustering
    config = WorkFlowConfig(
        clustering_config=ClusteringConfig(
            algo_name='kmeans',
            algo_params={'n_clusters': 10}
        )
    )
    
    clustering = Clustering()
    
    # Process with progress tracking
    results = {
        'status': 'completed',
        'n_clusters': len(set(clustering.clusters)),
        'timestamp': datetime.now().isoformat()
    }
    
    return results

@app.callback(
    [
        Output('progress-bar', 'value'),
        Output('progress-text', 'children')
    ],
    Input('process-store', 'data')
)
def update_progress(data):
    """Update progress bar."""
    if data['status'] == 'idle':
        return 0, 'Ready'
    elif data['status'] == 'processing':
        # Calculate progress (simulated)
        return 50, 'Processing... 50%'
    elif data['status'] == 'completed':
        return 100, 'Complete!'
    
    return 0, 'Error'

@app.callback(
    Output('results-container', 'children'),
    Input('process-store', 'data')
)
def display_results(data):
    """Display results when process completes."""
    if data['status'] != 'completed':
        return ''
    
    return html.Div([
        html.H3('Results'),
        html.P(f"Number of clusters: {data.get('n_clusters')}"),
        html.P(f"Completed at: {data.get('timestamp')}")
    ])
```

**Key Points**:
- ✅ `dcc.Store` persists data between callbacks
- ✅ Progress updates in real-time
- ✅ Separates UI updates from computation
- ✅ Better user experience for long operations

### Pattern 7: Context-Based Callbacks

**Use Case**: Access session data, URL parameters, and global state

```python
import dash
from dash import dcc, html, Input, Output, State, callback_context
from dash.exceptions import PreventInitialCallback

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Location(id='url'),
    
    html.Button('Load Preset 1', id='preset-1-button'),
    html.Button('Load Preset 2', id='preset-2-button'),
    
    dcc.Store(id='session-store', storage_type='session'),
    
    html.Div(id='config-display'),
    html.Div(id='analysis-results')
])

@app.callback(
    Output('session-store', 'data'),
    [
        Input('preset-1-button', 'n_clicks'),
        Input('preset-2-button', 'n_clicks'),
        Input('url', 'search')
    ],
    State('session-store', 'data'),
    prevent_initial_call=True
)
def update_session(p1_clicks, p2_clicks, search, session_data):
    """Update session data based on button clicks or URL params."""
    ctx = callback_context
    
    if not ctx.triggered:
        raise PreventInitialCallback()
    
    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if session_data is None:
        session_data = {}
    
    if trigger_id == 'preset-1-button':
        session_data['config'] = WorkFlowConfig.get_preset('quick').to_dict()
    elif trigger_id == 'preset-2-button':
        session_data['config'] = WorkFlowConfig.get_preset('balanced').to_dict()
    elif trigger_id == 'url' and search:
        # Parse URL parameters
        params = parse_qs(search.lstrip('?'))
        session_data['preset'] = params.get('preset', ['balanced'])[0]
    
    return session_data

@app.callback(
    Output('config-display', 'children'),
    Input('session-store', 'data')
)
def display_config(session_data):
    """Display current configuration."""
    if session_data is None or 'config' not in session_data:
        return 'No configuration loaded'
    
    config = session_data['config']
    
    return html.Div([
        html.H3('Current Configuration'),
        html.Pre(json.dumps(config, indent=2))
    ])
```

**Key Points**:
- ✅ `callback_context` identifies which input triggered callback
- ✅ `dcc.Location` access URL and query parameters
- ✅ `dcc.Store` with session storage for user state
- ✅ Powerful for multi-page apps with shared state

---

## State Management

### Pattern: Using dcc.Store for State

```python
import dash
from dash import dcc, html, Input, Output, State

app = dash.Dash(__name__)

app.layout = html.Div([
    # Store components (invisible to user)
    dcc.Store(id='clustering-results-store'),
    dcc.Store(id='user-config-store', storage_type='session'),
    
    # UI Components
    html.Div([
        html.H2('Log Clustering Analysis'),
        
        # Configuration Section
        html.Div(id='config-section'),
        
        # Results Section
        html.Div(id='results-section')
    ])
])

# Update store when results are calculated
@app.callback(
    Output('clustering-results-store', 'data'),
    Input('run-button', 'n_clicks'),
    [State('dataset-dropdown', 'value')],
    prevent_initial_call=True
)
def calculate_clustering(n_clicks, dataset):
    """Calculate clustering and store results."""
    config = WorkFlowConfig(
        open_set_data_loader_config=OpenSetDataLoaderConfig(
            filepath=f'/data/{dataset}.log',
            dataset_name=dataset
        ),
        clustering_config=ClusteringConfig(algo_name='kmeans')
    )
    
    clustering = Clustering()
    clustering.execute_clustering(config)
    
    # Store results
    results = {
        'clusters': clustering.clusters.tolist(),
        'summary': clustering.get_cluster_summary().to_dict(),
        'timestamp': datetime.now().isoformat()
    }
    
    return results

# Display results from store
@app.callback(
    Output('results-section', 'children'),
    Input('clustering-results-store', 'data')
)
def display_results(results):
    """Display results from store."""
    if results is None:
        return 'No results yet. Run analysis first.'
    
    return html.Div([
        html.H3('Results'),
        html.P(f"Completed: {results['timestamp']}"),
        html.Table([
            html.Thead(
                html.Tr([html.Th('Cluster'), html.Th('Count')])
            ),
            html.Tbody([
                html.Tr([
                    html.Td(cluster),
                    html.Td(count)
                ])
                for cluster, count in results['summary'].items()
            ])
        ])
    ])

# Update config store when configuration changes
@app.callback(
    Output('user-config-store', 'data'),
    [
        Input('algo-dropdown', 'value'),
        Input('n-clusters-slider', 'value')
    ]
)
def update_config_store(algo, n_clusters):
    """Save user configuration to store."""
    return {
        'algorithm': algo,
        'n_clusters': n_clusters,
        'timestamp': datetime.now().isoformat()
    }
```

**Key Points**:
- ✅ `dcc.Store` persists data across callbacks
- ✅ `storage_type='session'` persists across browser refresh
- ✅ `storage_type='local'` persists across browser close
- ✅ Reduces redundant computations
- ✅ Enables undo/redo functionality

---

## Error Handling

### Pattern: Graceful Error Handling in Callbacks

```python
import dash
from dash import dcc, html, Input, Output
import traceback
from dash.exceptions import PreventInitialCallback

app = dash.Dash(__name__)

app.layout = html.Div([
    html.Button('Run Analysis', id='run-button'),
    html.Div(id='error-message', style={'color': 'red', 'display': 'none'}),
    html.Div(id='success-message', style={'color': 'green', 'display': 'none'}),
    html.Div(id='results-container')
])

@app.callback(
    [
        Output('error-message', 'children'),
        Output('error-message', 'style'),
        Output('success-message', 'children'),
        Output('success-message', 'style'),
        Output('results-container', 'children')
    ],
    Input('run-button', 'n_clicks'),
    prevent_initial_call=True
)
def run_analysis_with_error_handling(n_clicks):
    """Run analysis with comprehensive error handling."""
    
    error_style = {'color': 'red', 'display': 'none', 'padding': '10px'}
    success_style = {'color': 'green', 'display': 'none', 'padding': '10px'}
    
    try:
        if n_clicks is None or n_clicks == 0:
            raise PreventInitialCallback()
        
        # Validate inputs
        if not validate_inputs():
            error_msg = "Invalid input: Please check your parameters"
            error_style['display'] = 'block'
            return error_msg, error_style, '', success_style, ''
        
        # Run clustering
        config = WorkFlowConfig(
            clustering_config=ClusteringConfig(
                algo_name='kmeans',
                algo_params={'n_clusters': 10}
            )
        )
        
        clustering = Clustering()
        clustering.execute_clustering(config)
        
        # Success
        success_msg = "Analysis completed successfully!"
        success_style['display'] = 'block'
        
        results = html.Div([
            html.H3('Clustering Results'),
            html.P(f"Found {len(set(clustering.clusters))} clusters")
        ])
        
        return '', error_style, success_msg, success_style, results
    
    except ValueError as e:
        # Handle validation errors
        error_msg = f"Validation Error: {str(e)}"
        error_style['display'] = 'block'
        return error_msg, error_style, '', success_style, ''
    
    except FileNotFoundError as e:
        # Handle file errors
        error_msg = f"File Error: {str(e)}"
        error_style['display'] = 'block'
        return error_msg, error_style, '', success_style, ''
    
    except MemoryError:
        # Handle memory errors
        error_msg = "Out of Memory: Dataset too large. Try reducing sample size."
        error_style['display'] = 'block'
        return error_msg, error_style, '', success_style, ''
    
    except Exception as e:
        # Handle unexpected errors
        error_msg = f"Unexpected Error: {str(e)}\n{traceback.format_exc()}"
        error_style['display'] = 'block'
        
        # Log error for debugging
        print(f"ERROR: {error_msg}")
        
        return error_msg, error_style, '', success_style, ''

def validate_inputs():
    """Validate user inputs."""
    # Implement validation logic
    return True
```

**Key Points**:
- ✅ Try-except blocks for error handling
- ✅ Specific exception types for different errors
- ✅ User-friendly error messages
- ✅ Error logging for debugging
- ✅ Graceful degradation

---

## Performance Optimization

### Pattern: Caching with @app.callback

```python
import dash
from dash import dcc, html, Input, Output
from functools import lru_cache
import time

app = dash.Dash(__name__)

# LRU cache for expensive computations
@lru_cache(maxsize=128)
def expensive_clustering(dataset_name, n_clusters):
    """Cached clustering computation."""
    config = WorkFlowConfig(
        open_set_data_loader_config=OpenSetDataLoaderConfig(
            filepath=f'/data/{dataset_name}.log',
            dataset_name=dataset_name
        ),
        clustering_config=ClusteringConfig(
            algo_name='kmeans',
            algo_params={'n_clusters': n_clusters}
        )
    )
    
    clustering = Clustering()
    clustering.execute_clustering(config)
    return clustering

app.layout = html.Div([
    dcc.Dropdown(
        id='dataset-dropdown',
        options=[
            {'label': 'BGL', 'value': 'BGL'},
            {'label': 'HDFS', 'value': 'HDFS'}
        ],
        value='BGL'
    ),
    dcc.Slider(
        id='cluster-slider',
        min=2,
        max=20,
        value=10
    ),
    html.Div(id='cache-status'),
    dcc.Graph(id='results-graph')
])

@app.callback(
    [
        Output('cache-status', 'children'),
        Output('results-graph', 'figure')
    ],
    [
        Input('dataset-dropdown', 'value'),
        Input('cluster-slider', 'value')
    ]
)
def update_with_cache(dataset, n_clusters):
    """Update results using cached computation."""
    start_time = time.time()
    
    # Use cached function
    clustering = expensive_clustering(dataset, n_clusters)
    
    elapsed = time.time() - start_time
    
    # Cache info
    cache_info = expensive_clustering.cache_info()
    status = f"Completed in {elapsed:.2f}s | Cache hits: {cache_info.hits}"
    
    # Create graph
    fig = create_visualization(clustering)
    
    return status, fig

def create_visualization(clustering):
    """Create visualization from clustering results."""
    import plotly.graph_objects as go
    fig = go.Figure()
    # ... add traces ...
    return fig
```

**Key Points**:
- ✅ `@lru_cache` caches function results
- ✅ Avoids redundant computations
- ✅ Significant speedup for repeated analyses
- ✅ Configure `maxsize` based on memory

### Pattern: Debouncing User Input

```python
import dash
from dash import dcc, html, Input, Output
import time

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Input(
        id='search-input',
        type='text',
        placeholder='Search logs...'
    ),
    dcc.Store(id='debounce-store', data={'timestamp': 0}),
    html.Div(id='search-results')
])

@app.callback(
    Output('debounce-store', 'data'),
    Input('search-input', 'value')
)
def debounce_search(search_value):
    """Debounce search input - wait 1 second after user stops typing."""
    return {
        'timestamp': time.time(),
        'search_value': search_value
    }

@app.callback(
    Output('search-results', 'children'),
    Input('debounce-store', 'data')
)
def perform_search(debounce_data):
    """Perform search after debounce period."""
    if debounce_data is None:
        return ''
    
    search_value = debounce_data['search_value']
    
    if not search_value:
        return 'Enter search term...'
    
    # Perform search
    results = search_logs(search_value)
    
    return html.Div([
        html.P(f"Found {len(results)} results"),
        html.Ul([
            html.Li(result) for result in results[:10]
        ])
    ])

def search_logs(query):
    """Search logs by query."""
    # Implementation
    return []
```

**Key Points**:
- ✅ Reduces callback executions
- ✅ Saves computational resources
- ✅ Improves perceived performance
- ✅ Better for real-time search

---

## Common Use Cases

### Use Case 1: File Upload & Processing

```python
import dash
from dash import dcc, html, Input, Output
import base64
import io
import pandas as pd

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Upload(
        id='upload-data',
        children=html.Div(['Drag and Drop or ', html.A('Select Files')]),
        style={
            'width': '100%',
            'height': '60px',
            'lineHeight': '60px',
            'borderWidth': '1px',
            'borderStyle': 'dashed',
            'textAlign': 'center'
        }
    ),
    html.Div(id='upload-status'),
    dcc.Store(id='uploaded-data-store'),
    dcc.Graph(id='upload-graph')
])

@app.callback(
    [
        Output('upload-status', 'children'),
        Output('uploaded-data-store', 'data')
    ],
    Input('upload-data', 'contents'),
    State('upload-data', 'filename')
)
def parse_upload(contents, filename):
    """Parse uploaded file and store data."""
    if contents is None:
        return 'No file uploaded', None
    
    try:
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        
        if 'csv' in filename:
            df = pd.read_csv(io.StringIO(decoded.decode('utf-8')))
        elif 'log' in filename:
            df = parse_log_file(io.StringIO(decoded.decode('utf-8')))
        else:
            return 'Unsupported file type', None
        
        # Store data
        stored_data = {
            'filename': filename,
            'shape': list(df.shape),
            'columns': list(df.columns)
        }
        
        status = f"Uploaded {filename}: {df.shape[0]} rows, {df.shape[1]} columns"
        
        return status, stored_data
    
    except Exception as e:
        return f"Error: {str(e)}", None

@app.callback(
    Output('upload-graph', 'figure'),
    Input('uploaded-data-store', 'data')
)
def display_uploaded_data(data):
    """Display uploaded data visualization."""
    if data is None:
        import plotly.graph_objects as go
        fig = go.Figure()
        fig.add_annotation(text="Upload file to see visualization")
        return fig
    
    # Create visualization from stored data
    import plotly.graph_objects as go
    fig = go.Figure()
    # ... add traces based on data ...
    return fig
```

**Key Points**:
- ✅ `dcc.Upload` for file uploads
- ✅ Base64 decoding for file contents
- ✅ Error handling for invalid files
- ✅ Store data for reuse

### Use Case 2: Real-Time Dashboard Update

```python
import dash
from dash import dcc, html, Input, Output
import time
from threading import Thread

app = dash.Dash(__name__)

# Global variable for periodic updates
latest_metrics = {'timestamp': None, 'data': None}

app.layout = html.Div([
    dcc.Interval(
        id='interval-component',
        interval=5000,  # Update every 5 seconds
        n_intervals=0
    ),
    html.Div(id='metrics-container'),
    dcc.Graph(id='metrics-graph')
])

@app.callback(
    [
        Output('metrics-container', 'children'),
        Output('metrics-graph', 'figure')
    ],
    Input('interval-component', 'n_intervals')
)
def update_metrics(n):
    """Update metrics on interval."""
    # Fetch latest metrics
    metrics = get_latest_metrics()
    
    # Display metrics
    metrics_div = html.Div([
        html.H3('System Metrics'),
        html.P(f"Last updated: {metrics['timestamp']}"),
        html.P(f"Active jobs: {metrics.get('active_jobs', 0)}"),
        html.P(f"Completed: {metrics.get('completed', 0)}")
    ])
    
    # Create graph
    import plotly.graph_objects as go
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=metrics.get('times', []),
        y=metrics.get('values', []),
        mode='lines+markers',
        name='Metric'
    ))
    
    return metrics_div, fig

def get_latest_metrics():
    """Fetch latest system metrics."""
    return {
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'active_jobs': 3,
        'completed': 15,
        'times': list(range(10)),
        'values': [i * 2 for i in range(10)]
    }
```

**Key Points**:
- ✅ `dcc.Interval` for periodic updates
- ✅ Real-time metrics display
- ✅ Configurable update frequency
- ✅ Lightweight polling mechanism

---

## Debugging Callbacks

### Debugging Techniques

```python
import dash
from dash import dcc, html, Input, Output, callback_context
import logging

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = dash.Dash(__name__)

app.layout = html.Div([
    html.Button('Debug Button', id='debug-button'),
    html.Div(id='debug-output')
])

@app.callback(
    Output('debug-output', 'children'),
    Input('debug-button', 'n_clicks'),
    prevent_initial_call=True
)
def debug_callback(n_clicks):
    """Callback with extensive debugging."""
    
    # Method 1: Print to console
    print(f"DEBUG: n_clicks = {n_clicks}")
    
    # Method 2: Use logging
    logger.debug(f"Callback triggered with n_clicks={n_clicks}")
    
    # Method 3: Check callback context
    ctx = callback_context
    logger.debug(f"Trigger: {ctx.triggered}")
    logger.debug(f"Inputs: {ctx.inputs}")
    logger.debug(f"States: {ctx.states}")
    
    # Method 4: Return debug info to UI
    debug_info = {
        'n_clicks': n_clicks,
        'trigger': ctx.triggered,
        'timestamp': time.time()
    }
    
    return html.Div([
        html.H3('Debug Info'),
        html.Pre(json.dumps(debug_info, indent=2))
    ])

# Enable debug mode
if __name__ == '__main__':
    app.run_server(debug=True)  # Enables hot reloading
```

**Debugging Tips**:
- ✅ Use `print()` for quick debugging
- ✅ Use `logging` for production
- ✅ Check `callback_context` for trigger info
- ✅ Return debug info to UI for verification
- ✅ Use browser console for JavaScript errors
- ✅ Use Flask debugger for backend errors

---

## Best Practices

### 1. Single Responsibility Principle

```python
# ❌ BAD: Callback does everything
@app.callback(Output(...), Input(...))
def mega_callback(input_val):
    # Load data
    # Preprocess
    # Cluster
    # Generate visualization
    # Update multiple components
    return output

# ✅ GOOD: Separate callbacks by responsibility
@app.callback(Output('data-store', 'data'), Input('load-button', 'n_clicks'))
def load_data(n_clicks):
    # Load data only
    return data

@app.callback(Output('processed-store', 'data'), Input('data-store', 'data'))
def process_data(data):
    # Process data only
    return processed

@app.callback(Output('results-graph', 'figure'), Input('processed-store', 'data'))
def visualize_results(data):
    # Visualize only
    return figure
```

### 2. Use Appropriate Triggers

```python
# ❌ BAD: Callback fires on every slider change
@app.callback(Output(...), Input('slider', 'value'))
def callback(value):
    # Expensive computation on every change
    return result

# ✅ GOOD: Use button click as trigger
@app.callback(Output(...), Input('button', 'n_clicks'), State('slider', 'value'))
def callback(n_clicks, slider_value):
    # Expensive computation only on button click
    return result
```

### 3. Prevent Initial Call When Appropriate

```python
# ❌ BAD: Callback runs on page load
@app.callback(Output(...), Input('button', 'n_clicks'))
def callback(n_clicks):
    # Expensive operation runs on startup
    return result

# ✅ GOOD: Prevent initial call
@app.callback(
    Output(...),
    Input('button', 'n_clicks'),
    prevent_initial_call=True
)
def callback(n_clicks):
    # Expensive operation only on user action
    return result
```

### 4. Use Store for Intermediate Results

```python
# ❌ BAD: Recompute data in every callback
@app.callback(Output('output1', ...), Input('input', ...))
def callback1(val):
    data = load_and_process(val)  # Expensive
    return visualization1(data)

@app.callback(Output('output2', ...), Input('input', ...))
def callback2(val):
    data = load_and_process(val)  # Same expensive operation
    return visualization2(data)

# ✅ GOOD: Compute once, share via store
@app.callback(Output('data-store', 'data'), Input('input', ...))
def compute_data(val):
    return load_and_process(val)

@app.callback(Output('output1', ...), Input('data-store', 'data'))
def callback1(data):
    return visualization1(data)

@app.callback(Output('output2', ...), Input('data-store', 'data'))
def callback2(data):
    return visualization2(data)
```

### 5. Error Messages for Users

```python
# ✅ GOOD: Clear error messages
@app.callback(Output('output', ...), Input('button', ...))
def callback(trigger):
    try:
        result = process_data()
        return result
    except ValueError:
        return "Error: Invalid input format"
    except FileNotFoundError:
        return "Error: Data file not found"
    except MemoryError:
        return "Error: Dataset too large. Try reducing sample size."
    except Exception as e:
        return f"Unexpected error: {str(e)}"
```

---

## Complete Examples

### Example 1: Complete Clustering UI

```python
import dash
from dash import dcc, html, Input, Output, State, callback_context
import plotly.graph_objects as go
from datetime import datetime
import json

app = dash.Dash(__name__)

app.layout = html.Div([
    html.Div([
        html.H1('LogAI - Log Clustering'),
        html.Hr()
    ]),
    
    # Configuration Section
    html.Div([
        html.H2('Configuration'),
        html.Div([
            html.Label('Dataset:'),
            dcc.Dropdown(
                id='dataset-dropdown',
                options=[
                    {'label': 'BGL', 'value': 'BGL'},
                    {'label': 'HDFS', 'value': 'HDFS'},
                    {'label': 'Thunder', 'value': 'Thunder'}
                ],
                value='BGL'
            )
        ]),
        
        html.Div([
            html.Label('Algorithm:'),
            dcc.Dropdown(
                id='algo-dropdown',
                options=[
                    {'label': 'KMeans', 'value': 'kmeans'},
                    {'label': 'DBSCAN', 'value': 'dbscan'},
                    {'label': 'BIRCH', 'value': 'birch'}
                ],
                value='kmeans'
            )
        ]),
        
        html.Div([
            html.Label('Number of Clusters:'),
            dcc.Slider(
                id='clusters-slider',
                min=2,
                max=50,
                step=1,
                value=10,
                marks={i: str(i) for i in range(2, 51, 5)}
            )
        ]),
        
        html.Button('Run Clustering', id='run-button', n_clicks=0),
        html.Div(id='run-status')
    ], style={'padding': '20px', 'border': '1px solid #ccc'}),
    
    html.Hr(),
    
    # Results Section
    html.Div([
        html.H2('Results'),
        dcc.Store(id='results-store'),
        
        html.Div(id='results-summary'),
        dcc.Graph(id='cluster-graph'),
        dcc.Graph(id='distribution-graph')
    ], style={'padding': '20px'}),
    
    html.Hr(),
    
    # Cluster Details Section
    html.Div([
        html.H2('Cluster Details'),
        html.Div(id='cluster-details-table')
    ], style={'padding': '20px'})
])

@app.callback(
    [
        Output('results-store', 'data'),
        Output('run-status', 'children')
    ],
    Input('run-button', 'n_clicks'),
    [
        State('dataset-dropdown', 'value'),
        State('algo-dropdown', 'value'),
        State('clusters-slider', 'value')
    ],
    prevent_initial_call=True
)
def run_clustering(n_clicks, dataset, algorithm, n_clusters):
    """Run clustering analysis."""
    try:
        # Build configuration
        config = WorkFlowConfig(
            open_set_data_loader_config=OpenSetDataLoaderConfig(
                filepath=f'/data/{dataset}.log',
                dataset_name=dataset,
                sample_size=10000
            ),
            clustering_config=ClusteringConfig(
                algo_name=algorithm,
                algo_params={'n_clusters': n_clusters} if algorithm == 'kmeans' else {}
            )
        )
        
        # Execute
        clustering = Clustering()
        clustering.execute_clustering(config)
        
        # Store results
        results = {
            'clusters': clustering.clusters.tolist(),
            'summary': clustering.get_cluster_summary().to_dict(),
            'timestamp': datetime.now().isoformat(),
            'dataset': dataset,
            'algorithm': algorithm,
            'n_clusters': n_clusters
        }
        
        status = f"✓ Clustering completed at {datetime.now().strftime('%H:%M:%S')}"
        
        return results, status
    
    except Exception as e:
        return None, f"✗ Error: {str(e)}"

@app.callback(
    Output('results-summary', 'children'),
    Input('results-store', 'data')
)
def display_summary(results):
    """Display results summary."""
    if results is None:
        return 'No results yet. Run clustering to see results.'
    
    return html.Div([
        html.P(f"Dataset: {results['dataset']}"),
        html.P(f"Algorithm: {results['algorithm']}"),
        html.P(f"Clusters: {results['n_clusters']}"),
        html.P(f"Timestamp: {results['timestamp']}")
    ])

@app.callback(
    Output('cluster-graph', 'figure'),
    Input('results-store', 'data')
)
def display_cluster_graph(results):
    """Display cluster visualization."""
    if results is None:
        fig = go.Figure()
        fig.add_annotation(text="Run clustering to see visualization")
        return fig
    
    # Create visualization
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=results['clusters'],
        nbinsx=len(set(results['clusters'])),
        name='Cluster Distribution'
    ))
    fig.update_layout(
        title='Cluster Distribution',
        xaxis_title='Cluster ID',
        yaxis_title='Number of Logs'
    )
    return fig

@app.callback(
    Output('distribution-graph', 'figure'),
    Input('results-store', 'data')
)
def display_distribution(results):
    """Display cluster size distribution."""
    if results is None:
        fig = go.Figure()
        return fig
    
    summary = results['summary']
    clusters = list(summary.keys())
    counts = list(summary.values())
    
    fig = go.Figure(data=[
        go.Pie(labels=clusters, values=counts)
    ])
    fig.update_layout(title='Cluster Size Distribution')
    return fig

@app.callback(
    Output('cluster-details-table', 'children'),
    Input('results-store', 'data')
)
def display_cluster_details(results):
    """Display detailed cluster information."""
    if results is None:
        return 'No results available.'
    
    summary = results['summary']
    
    return html.Table([
        html.Thead(
            html.Tr([
                html.Th('Cluster ID'),
                html.Th('Log Count'),
                html.Th('Percentage')
            ])
        ),
        html.Tbody([
            html.Tr([
                html.Td(cluster),
                html.Td(count),
                html.Td(f"{100 * count / sum(summary.values()):.1f}%")
            ])
            for cluster, count in summary.items()
        ])
    ], style={'width': '100%', 'border-collapse': 'collapse'})

if __name__ == '__main__':
    app.run_server(debug=True)
```

---

**See also**:
- [System Architecture](03-SYSTEM-ARCHITECTURE.md) - UI component structure
- [API Reference](05-API-REFERENCE.md) - Classes and methods
- [Configuration Guide](08-CONFIGURATION.md) - Configuration options

---

**Last Updated**: December 16, 2025
**Callbacks Guide Version**: 1.0.0
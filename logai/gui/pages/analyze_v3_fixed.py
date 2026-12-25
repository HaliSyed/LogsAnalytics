"""
Analyze Page - Version 3.0
Fixed: White-on-white text visibility issue
"""

import dash
from dash import dcc, html, Input, Output, State, callback_context
import plotly.graph_objects as go
from datetime import datetime
import json
from logai.applications.application_interfaces import WorkFlowConfig
from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig
from logai.analysis.clustering import ClusteringConfig
from logai.gui.demo.log_clustering import Clustering

# ============================================================================
# CSS FIXES FOR VERSION 3.0 - WHITE TEXT VISIBILITY
# ============================================================================

ANALYZE_PAGE_CSS = """
<style>
/* ===== INPUT ELEMENTS ===== */
input[type="text"],
input[type="number"],
input[type="email"],
input[type="password"],
textarea,
select,
.form-control,
.dash-input {
    background-color: #ffffff !important;
    color: #222222 !important;
    border: 1px solid #cccccc !important;
    padding: 8px 12px !important;
    border-radius: 4px !important;
    font-size: 14px !important;
}

input[type="text"]::placeholder,
input[type="number"]::placeholder,
textarea::placeholder {
    color: #999999 !important;
    opacity: 1 !important;
}

input[type="text"]:focus,
input[type="number"]:focus,
textarea:focus,
select:focus {
    background-color: #ffffff !important;
    color: #222222 !important;
    border-color: #0066cc !important;
    box-shadow: 0 0 0 3px rgba(0, 102, 204, 0.1) !important;
    outline: none !important;
}

/* ===== DROPDOWN MENUS ===== */
.Select-control {
    background-color: #ffffff !important;
    border-color: #cccccc !important;
    border-radius: 4px !important;
}

.Select-control,
.Select-menu-outer,
.Select-option {
    color: #222222 !important;
}

.Select-input > input {
    color: #222222 !important;
}

.Select-placeholder {
    color: #999999 !important;
}

.Select-option {
    background-color: #ffffff !important;
    color: #222222 !important;
    padding: 8px 10px !important;
}

.Select-option:hover,
.Select-option.is-focused {
    background-color: #f0f0f0 !important;
    color: #222222 !important;
}

.Select-option.is-selected {
    background-color: #0066cc !important;
    color: #ffffff !important;
}

.Select-arrow {
    border-color: #666666 !important;
}

/* ===== LABELS ===== */
label,
.label,
.form-label {
    color: #333333 !important;
    font-weight: 500 !important;
    margin-bottom: 8px !important;
}

/* ===== HEADERS ===== */
h1 {
    color: #1a1a1a !important;
    font-weight: 600 !important;
}

h2 {
    color: #222222 !important;
    font-weight: 600 !important;
}

h3 {
    color: #333333 !important;
    font-weight: 500 !important;
}

h4, h5, h6 {
    color: #444444 !important;
    font-weight: 500 !important;
}

/* ===== TEXT & PARAGRAPHS ===== */
p,
span,
div,
.text,
.content {
    color: #222222 !important;
}

/* ===== BUTTONS ===== */
button,
.btn,
.button {
    color: #ffffff !important;
    background-color: #0066cc !important;
    border: 1px solid #004499 !important;
    padding: 10px 20px !important;
    border-radius: 4px !important;
    font-weight: 500 !important;
    cursor: pointer !important;
}

button:hover,
.btn:hover {
    background-color: #0052a3 !important;
    border-color: #003d7a !important;
}

button:active,
.btn:active {
    background-color: #004080 !important;
}

button:disabled,
.btn:disabled {
    background-color: #cccccc !important;
    border-color: #999999 !important;
    color: #666666 !important;
    cursor: not-allowed !important;
}

/* ===== CONTAINERS & CARDS ===== */
.panel,
.card,
.box,
.container,
.card-body {
    background-color: #ffffff !important;
    color: #222222 !important;
    border: 1px solid #dddddd !important;
}

.panel-header,
.card-header {
    background-color: #f8f8f8 !important;
    color: #222222 !important;
    border-bottom: 1px solid #dddddd !important;
    padding: 15px !important;
}

.panel-body,
.card-body {
    background-color: #ffffff !important;
    color: #222222 !important;
    padding: 15px !important;
}

/* ===== STATUS MESSAGES ===== */
.alert,
.message,
.status-message,
.result-box,
.info-box {
    color: #222222 !important;
    padding: 12px 15px !important;
    border-radius: 4px !important;
}

.alert-info,
.status-info {
    background-color: #e8f4f8 !important;
    border: 1px solid #b0d4e3 !important;
    color: #0c5460 !important;
}

.alert-success,
.status-success {
    background-color: #d4edda !important;
    border: 1px solid #c3e6cb !important;
    color: #155724 !important;
}

.alert-warning,
.status-warning {
    background-color: #fff3cd !important;
    border: 1px solid #ffeaa7 !important;
    color: #856404 !important;
}

.alert-danger,
.alert-error,
.status-error {
    background-color: #f8d7da !important;
    border: 1px solid #f5c6cb !important;
    color: #721c24 !important;
}

/* ===== DATA TABLES ===== */
.dash-table-container {
    color: #222222 !important;
}

.dash-table-cell {
    background-color: #ffffff !important;
    color: #222222 !important;
    border: 1px solid #e0e0e0 !important;
    padding: 10px !important;
}

.dash-table-cell.header {
    background-color: #e6e6e6 !important;
    color: #000000 !important;
    font-weight: 600 !important;
    border: 1px solid #cccccc !important;
}

table {
    background-color: #ffffff !important;
    color: #222222 !important;
}

table thead {
    background-color: #e6e6e6 !important;
    color: #000000 !important;
}

table tbody tr:nth-child(even) {
    background-color: #f9f9f9 !important;
}

table tbody tr:hover {
    background-color: #f0f0f0 !important;
}

table td,
table th {
    color: #222222 !important;
    padding: 10px !important;
    border: 1px solid #e0e0e0 !important;
}

/* ===== GRAPHS ===== */
.plotly-graph {
    background-color: #ffffff !important;
}

.plot-container {
    background-color: #ffffff !important;
}

/* ===== SLIDERS ===== */
.Slider {
    color: #222222 !important;
}

.rc-slider {
    background-color: transparent !important;
}

.rc-slider-track {
    background-color: #0066cc !important;
}

.rc-slider-handle {
    border-color: #0066cc !important;
    background-color: #0066cc !important;
}

/* ===== TABS ===== */
.nav-tabs {
    background-color: #f0f0f0 !important;
    border-bottom: 2px solid #cccccc !important;
}

.nav-tabs .nav-link {
    color: #333333 !important;
    background-color: transparent !important;
    border: 1px solid transparent !important;
}

.nav-tabs .nav-link:hover {
    border-color: #cccccc !important;
    color: #000000 !important;
}

.nav-tabs .nav-link.active {
    color: #ffffff !important;
    background-color: #0066cc !important;
    border: 1px solid #0066cc !important;
}

.tab-content {
    background-color: #ffffff !important;
    color: #222222 !important;
    border: 1px solid #cccccc !important;
}

/* ===== MODALS ===== */
.modal-content {
    background-color: #ffffff !important;
    color: #222222 !important;
}

.modal-header {
    background-color: #f8f8f8 !important;
    color: #222222 !important;
    border-bottom: 1px solid #dddddd !important;
    padding: 15px !important;
}

.modal-body {
    background-color: #ffffff !important;
    color: #222222 !important;
    padding: 20px !important;
}

.modal-footer {
    background-color: #f8f8f8 !important;
    border-top: 1px solid #dddddd !important;
    padding: 15px !important;
}

.close {
    color: #222222 !important;
}

/* ===== SCROLLBARS ===== */
::-webkit-scrollbar {
    width: 12px;
    height: 12px;
}

::-webkit-scrollbar-track {
    background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
    background: #888;
    border-radius: 6px;
}

::-webkit-scrollbar-thumb:hover {
    background: #555;
}

/* ===== GENERAL FIXES ===== */
body {
    background-color: #ffffff !important;
    color: #222222 !important;
}

main {
    background-color: #ffffff !important;
    color: #222222 !important;
}

* {
    box-sizing: border-box;
}

/* Ensure no white text on white background */
[style*="color: white"],
[style*="color:#fff"],
[style*="color: #ffffff"],
[style*="color:#ffffff"] {
    color: #222222 !important;
}
</style>
"""

def get_layout():
    """
    Get the analyze page layout with fixed text colors (v3.0).
    """
    return html.Div([
        # Inject CSS fixes
        html.Style(ANALYZE_PAGE_CSS.replace('<style>', '').replace('</style>', '')),
        
        # Header
        html.Div([
            html.H1("📊 Log Analysis", style={
                'color': '#1a1a1a',
                'margin': '0',
                'paddingTop': '20px',
                'paddingBottom': '20px'
            })
        ], style={
            'background-color': '#f0f0f0',
            'borderBottom': '1px solid #cccccc'
        }),
        
        # Main Container
        html.Div([
            html.Div([
                # ===== CONFIGURATION SECTION =====
                html.Div([
                    html.H2("⚙️ Configuration", style={'color': '#222222'}),
                    
                    # Dataset Selection
                    html.Div([
                        html.Label("📁 Select Dataset", style={
                            'color': '#333333',
                            'display': 'block',
                            'marginBottom': '8px',
                            'fontWeight': '600'
                        }),
                        dcc.Dropdown(
                            id='analyze-dataset-dropdown',
                            options=[
                                {'label': '📊 BGL Dataset', 'value': 'BGL'},
                                {'label': '🔗 HDFS Dataset', 'value': 'HDFS'},
                                {'label': '⚡ Thunder Dataset', 'value': 'Thunder'}
                            ],
                            value='BGL'
                        )
                    ], style={
                        'marginBottom': '20px'
                    }),
                    
                    # Algorithm Selection
                    html.Div([
                        html.Label("🤖 Select Algorithm", style={
                            'color': '#333333',
                            'display': 'block',
                            'marginBottom': '8px',
                            'fontWeight': '600'
                        }),
                        dcc.Dropdown(
                            id='analyze-algo-dropdown',
                            options=[
                                {'label': 'KMeans Clustering', 'value': 'kmeans'},
                                {'label': 'DBSCAN Clustering', 'value': 'dbscan'},
                                {'label': 'BIRCH Clustering', 'value': 'birch'}
                            ],
                            value='kmeans'
                        )
                    ], style={
                        'marginBottom': '20px'
                    }),
                    
                    # Number of Clusters
                    html.Div([
                        html.Label("🎯 Number of Clusters", style={
                            'color': '#333333',
                            'display': 'block',
                            'marginBottom': '8px',
                            'fontWeight': '600'
                        }),
                        dcc.Slider(
                            id='analyze-clusters-slider',
                            min=2,
                            max=50,
                            step=1,
                            value=10,
                            marks={i: str(i) for i in range(2, 51, 5)},
                            tooltip={"placement": "bottom", "always_visible": True}
                        )
                    ], style={
                        'marginBottom': '20px'
                    }),
                    
                    # Sample Size
                    html.Div([
                        html.Label("📈 Sample Size (0 = all)", style={
                            'color': '#333333',
                            'display': 'block',
                            'marginBottom': '8px',
                            'fontWeight': '600'
                        }),
                        dcc.Input(
                            id='analyze-sample-size',
                            type='number',
                            placeholder='Enter sample size (0 for all)',
                            value=10000,
                            style={
                                'width': '100%',
                                'padding': '10px',
                                'border': '1px solid #cccccc',
                                'borderRadius': '4px',
                                'boxSizing': 'border-box'
                            }
                        )
                    ], style={
                        'marginBottom': '20px'
                    }),
                    
                    # Run Button
                    html.Div([
                        html.Button(
                            '▶️ Run Analysis',
                            id='analyze-run-button',
                            n_clicks=0,
                            style={
                                'width': '100%',
                                'padding': '12px 20px',
                                'backgroundColor': '#0066cc',
                                'color': '#ffffff',
                                'border': '1px solid #004499',
                                'borderRadius': '4px',
                                'fontSize': '16px',
                                'fontWeight': 'bold',
                                'cursor': 'pointer'
                            }
                        )
                    ], style={
                        'marginTop': '20px'
                    })
                    
                ], style={
                    'padding': '20px',
                    'backgroundColor': '#f9f9f9',
                    'border': '1px solid #dddddd',
                    'borderRadius': '4px',
                    'marginBottom': '20px'
                }),
                
                # ===== RESULTS SECTION =====
                html.Div([
                    html.H2("📈 Analysis Results", style={'color': '#222222'}),
                    
                    # Status Message
                    html.Div(
                        id='analyze-status',
                        style={
                            'padding': '12px 15px',
                            'backgroundColor': '#e8f4f8',
                            'border': '1px solid #b0d4e3',
                            'borderRadius': '4px',
                            'color': '#0c5460',
                            'marginBottom': '20px',
                            'display': 'none'
                        }
                    ),
                    
                    # Summary Box
                    html.Div(
                        id='analyze-summary',
                        style={
                            'padding': '15px',
                            'backgroundColor': '#ffffff',
                            'border': '1px solid #cccccc',
                            'borderRadius': '4px',
                            'color': '#222222',
                            'marginBottom': '20px'
                        }
                    ),
                    
                    # Graph
                    dcc.Graph(
                        id='analyze-cluster-graph',
                        style={
                            'backgroundColor': '#ffffff',
                            'borderRadius': '4px',
                            'marginBottom': '20px'
                        }
                    ),
                    
                    # Distribution Graph
                    dcc.Graph(
                        id='analyze-distribution-graph',
                        style={
                            'backgroundColor': '#ffffff',
                            'borderRadius': '4px',
                            'marginBottom': '20px'
                        }
                    ),
                    
                    # Cluster Details Table
                    html.Div([
                        html.H3("🔍 Cluster Details", style={'color': '#222222'}),
                        html.Div(
                            id='analyze-cluster-table',
                            style={
                                'backgroundColor': '#ffffff',
                                'border': '1px solid #cccccc',
                                'borderRadius': '4px',
                                'color': '#222222',
                                'overflowX': 'auto'
                            }
                        )
                    ], style={
                        'marginBottom': '20px'
                    })
                    
                ], style={
                    'padding': '20px',
                    'backgroundColor': '#f9f9f9',
                    'border': '1px solid #dddddd',
                    'borderRadius': '4px'
                })
                
            ], style={
                'maxWidth': '1200px',
                'margin': '0 auto',
                'padding': '20px'
            })
        ], style={
            'backgroundColor': '#ffffff',
            'color': '#222222',
            'minHeight': '100vh'
        }),
        
        # Store for results
        dcc.Store(id='analyze-results-store')
    ])


# ============================================================================
# CALLBACKS
# ============================================================================

def register_callbacks(app):
    """Register all callbacks for analyze page."""
    
    @app.callback(
        [
            Output('analyze-results-store', 'data'),
            Output('analyze-status', 'children'),
            Output('analyze-status', 'style')
        ],
        Input('analyze-run-button', 'n_clicks'),
        [
            State('analyze-dataset-dropdown', 'value'),
            State('analyze-algo-dropdown', 'value'),
            State('analyze-clusters-slider', 'value'),
            State('analyze-sample-size', 'value')
        ],
        prevent_initial_call=True
    )
    def run_analysis(n_clicks, dataset, algorithm, n_clusters, sample_size):
        """Run clustering analysis."""
        try:
            if n_clicks is None or n_clicks == 0:
                return None, '', {'display': 'none'}
            
            # Prepare configuration
            sample = sample_size if sample_size and sample_size > 0 else None
            
            config = WorkFlowConfig(
                open_set_data_loader_config=OpenSetDataLoaderConfig(
                    filepath=f'/data/{dataset}.log',
                    dataset_name=dataset,
                    sample_size=sample
                ),
                clustering_config=ClusteringConfig(
                    algo_name=algorithm,
                    algo_params={
                        'n_clusters': n_clusters if algorithm == 'kmeans' else {}
                    }
                )
            )
            
            # Execute clustering
            clustering = Clustering()
            clustering.execute_clustering(config)
            
            # Store results
            results = {
                'clusters': clustering.clusters.tolist(),
                'summary': clustering.get_cluster_summary().to_dict(),
                'dataset': dataset,
                'algorithm': algorithm,
                'timestamp': datetime.now().isoformat()
            }
            
            status = f"✅ Analysis completed at {datetime.now().strftime('%H:%M:%S')}"
            status_style = {
                'padding': '12px 15px',
                'backgroundColor': '#d4edda',
                'border': '1px solid #c3e6cb',
                'borderRadius': '4px',
                'color': '#155724',
                'marginBottom': '20px',
                'display': 'block'
            }
            
            return results, status, status_style
        
        except Exception as e:
            error_msg = f"❌ Error: {str(e)}"
            error_style = {
                'padding': '12px 15px',
                'backgroundColor': '#f8d7da',
                'border': '1px solid #f5c6cb',
                'borderRadius': '4px',
                'color': '#721c24',
                'marginBottom': '20px',
                'display': 'block'
            }
            return None, error_msg, error_style
    
    @app.callback(
        Output('analyze-summary', 'children'),
        Input('analyze-results-store', 'data')
    )
    def update_summary(results):
        """Update results summary."""
        if results is None:
            return html.Div([
                html.P("👈 Select configuration and click 'Run Analysis' to start", 
                      style={'color': '#999999', 'fontStyle': 'italic'})
            ])
        
        return html.Div([
            html.P(f"📊 Dataset: {results['dataset']}", style={'color': '#222222'}),
            html.P(f"🤖 Algorithm: {results['algorithm'].upper()}", style={'color': '#222222'}),
            html.P(f"🎯 Number of Clusters: {len(set(results['clusters']))}", 
                  style={'color': '#222222'}),
            html.P(f"🕐 Completed: {results['timestamp']}", style={'color': '#999999', 'fontSize': '12px'})
        ])
    
    @app.callback(
        Output('analyze-cluster-graph', 'figure'),
        Input('analyze-results-store', 'data')
    )
    def update_cluster_graph(results):
        """Update cluster visualization."""
        if results is None:
            fig = go.Figure()
            fig.add_annotation(
                text="📊 Run analysis to see cluster distribution",
                showarrow=False
            )
            return fig
        
        clusters = results['clusters']
        unique_clusters = len(set(clusters))
        
        fig = go.Figure(data=[
            go.Histogram(
                x=clusters,
                nbinsx=unique_clusters,
                marker=dict(color='#0066cc'),
                name='Cluster Distribution'
            )
        ])
        
        fig.update_layout(
            title='Cluster Distribution',
            xaxis_title='Cluster ID',
            yaxis_title='Number of Logs',
            template='plotly_white',
            font=dict(color='#222222', family='Arial'),
            hovermode='x unified'
        )
        
        return fig
    
    @app.callback(
        Output('analyze-distribution-graph', 'figure'),
        Input('analyze-results-store', 'data')
    )
    def update_distribution_graph(results):
        """Update cluster size distribution pie chart."""
        if results is None:
            fig = go.Figure()
            return fig
        
        summary = results['summary']
        clusters = list(summary.keys())
        counts = list(summary.values())
        
        fig = go.Figure(data=[
            go.Pie(
                labels=clusters,
                values=counts,
                marker=dict(line=dict(color='#ffffff', width=2)),
                textposition='inside',
                textinfo='label+percent'
            )
        ])
        
        fig.update_layout(
            title='Cluster Size Distribution',
            template='plotly_white',
            font=dict(color='#222222', family='Arial'),
            showlegend=True
        )
        
        return fig
    
    @app.callback(
        Output('analyze-cluster-table', 'children'),
        Input('analyze-results-store', 'data')
    )
    def update_cluster_table(results):
        """Update cluster details table."""
        if results is None:
            return html.P("No data available", style={'color': '#999999'})
        
        summary = results['summary']
        total_logs = sum(summary.values())
        
        rows = []
        for cluster_id, count in sorted(summary.items()):
            percentage = (count / total_logs * 100) if total_logs > 0 else 0
            rows.append(
                html.Tr([
                    html.Td(cluster_id, style={'color': '#222222', 'padding': '10px'}),
                    html.Td(str(count), style={'color': '#222222', 'padding': '10px'}),
                    html.Td(f"{percentage:.1f}%", style={'color': '#222222', 'padding': '10px'})
                ])
            )
        
        return html.Table([
            html.Thead(
                html.Tr([
                    html.Th('Cluster ID', style={
                        'color': '#000000',
                        'backgroundColor': '#e6e6e6',
                        'padding': '10px',
                        'fontWeight': '600'
                    }),
                    html.Th('Log Count', style={
                        'color': '#000000',
                        'backgroundColor': '#e6e6e6',
                        'padding': '10px',
                        'fontWeight': '600'
                    }),
                    html.Th('Percentage', style={
                        'color': '#000000',
                        'backgroundColor': '#e6e6e6',
                        'padding': '10px',
                        'fontWeight': '600'
                    })
                ])
            ),
            html.Tbody(rows)
        ], style={
            'width': '100%',
            'borderCollapse': 'collapse',
            'color': '#222222'
        })
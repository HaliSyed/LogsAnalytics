"""
Version 3.0 Fixes - UI Text Visibility
Fix for white background + white text issue on analyze page
"""

import dash
from dash import dcc, html
import css_fixes

# CSS FIX for white-on-white text visibility
ANALYZE_PAGE_CSS_FIXES = """
/* Fix 1: Input boxes with white background and dark text */
input[type="text"],
input[type="number"],
textarea,
.form-control {
    background-color: #ffffff !important;
    color: #222222 !important;
    border: 1px solid #cccccc !important;
}

input[type="text"]::placeholder,
textarea::placeholder {
    color: #999999 !important;
}

/* Fix 2: Dropdown menus */
.Select-control,
.Select-menu-outer,
.Select-option {
    background-color: #ffffff !important;
    color: #222222 !important;
}

.Select-option.is-selected {
    background-color: #0066cc !important;
    color: #ffffff !important;
}

/* Fix 3: Card/Panel backgrounds */
.panel,
.card,
.analysis-card {
    background-color: #f9f9f9 !important;
    color: #222222 !important;
    border: 1px solid #dddddd !important;
}

/* Fix 4: Tab content */
.dash-table-container,
.dash-table-cell {
    background-color: #ffffff !important;
    color: #222222 !important;
}

/* Fix 5: Alert/Status messages */
.alert,
.status-message,
.result-box {
    background-color: #f0f0f0 !important;
    color: #222222 !important;
}

/* Fix 6: Buttons */
button,
.btn {
    color: #ffffff !important;
    background-color: #0066cc !important;
    border: 1px solid #004499 !important;
}

button:hover {
    background-color: #0052a3 !important;
}

/* Fix 7: Labels */
label,
.label {
    color: #333333 !important;
}

/* Fix 8: Headers */
h1, h2, h3, h4, h5, h6 {
    color: #222222 !important;
}

/* Fix 9: General text */
p, span, div {
    color: #333333 !important;
}

/* Fix 10: Data table cells */
.dash-spreadsheet-container {
    background-color: #ffffff !important;
}

.dash-spreadsheet-cell {
    color: #222222 !important;
    background-color: #ffffff !important;
}

.dash-spreadsheet-cell.header {
    background-color: #e6e6e6 !important;
    color: #000000 !important;
}

/* Fix 11: Modal dialogs */
.modal-content,
.modal-body {
    background-color: #ffffff !important;
    color: #222222 !important;
}

.modal-header {
    background-color: #f8f8f8 !important;
    color: #222222 !important;
    border-bottom: 1px solid #dddddd !important;
}

/* Fix 12: Scrollbars */
::-webkit-scrollbar {
    width: 12px;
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
"""

def get_analyze_page_layout():
    """
    Updated analyze page layout with proper text colors.
    """
    return html.Div([
        html.Style(ANALYZE_PAGE_CSS_FIXES),
        
        # Header
        html.Div([
            html.H1("Log Analysis", style={
                'color': '#222222',
                'padding': '20px',
                'margin': '0'
            })
        ], style={
            'background-color': '#f0f0f0',
            'border-bottom': '1px solid #cccccc'
        }),
        
        # Configuration Section
        html.Div([
            html.H2("Configuration", style={'color': '#222222'}),
            
            # Dataset Selection
            html.Div([
                html.Label("Select Dataset:", style={'color': '#333333'}),
                dcc.Dropdown(
                    id='analyze-dataset-dropdown',
                    options=[
                        {'label': 'BGL', 'value': 'BGL'},
                        {'label': 'HDFS', 'value': 'HDFS'},
                        {'label': 'Thunder', 'value': 'Thunder'}
                    ],
                    value='BGL',
                    style={
                        'color': '#222222',
                        'backgroundColor': '#ffffff'
                    }
                )
            ], style={
                'marginBottom': '15px',
                'padding': '10px',
                'backgroundColor': '#ffffff',
                'border': '1px solid #cccccc',
                'borderRadius': '4px'
            }),
            
            # Algorithm Selection
            html.Div([
                html.Label("Select Algorithm:", style={'color': '#333333'}),
                dcc.Dropdown(
                    id='analyze-algo-dropdown',
                    options=[
                        {'label': 'KMeans', 'value': 'kmeans'},
                        {'label': 'DBSCAN', 'value': 'dbscan'},
                        {'label': 'BIRCH', 'value': 'birch'}
                    ],
                    value='kmeans',
                    style={
                        'color': '#222222',
                        'backgroundColor': '#ffffff'
                    }
                )
            ], style={
                'marginBottom': '15px',
                'padding': '10px',
                'backgroundColor': '#ffffff',
                'border': '1px solid #cccccc',
                'borderRadius': '4px'
            }),
            
            # Number of Clusters
            html.Div([
                html.Label("Number of Clusters:", style={'color': '#333333'}),
                dcc.Slider(
                    id='analyze-clusters-slider',
                    min=2,
                    max=50,
                    step=1,
                    value=10,
                    marks={i: str(i) for i in range(2, 51, 5)}
                )
            ], style={
                'marginBottom': '15px',
                'padding': '10px',
                'backgroundColor': '#ffffff',
                'border': '1px solid #cccccc',
                'borderRadius': '4px'
            }),
            
            # Run Button
            html.Div([
                html.Button(
                    'Run Analysis',
                    id='analyze-run-button',
                    n_clicks=0,
                    style={
                        'backgroundColor': '#0066cc',
                        'color': '#ffffff',
                        'padding': '10px 20px',
                        'border': 'none',
                        'borderRadius': '4px',
                        'cursor': 'pointer',
                        'fontSize': '16px',
                        'fontWeight': 'bold'
                    }
                )
            ], style={
                'textAlign': 'center',
                'padding': '10px'
            })
            
        ], style={
            'padding': '20px',
            'backgroundColor': '#f9f9f9',
            'borderRadius': '4px',
            'marginBottom': '20px'
        }),
        
        # Status Message
        html.Div(
            id='analyze-status',
            style={
                'color': '#222222',
                'padding': '10px',
                'backgroundColor': '#e8f4f8',
                'border': '1px solid #b0d4e3',
                'borderRadius': '4px',
                'marginBottom': '20px',
                'display': 'none'
            }
        ),
        
        # Results Section
        html.Div([
            html.H2("Results", style={'color': '#222222'}),
            
            # Summary
            html.Div(
                id='analyze-summary',
                style={
                    'color': '#222222',
                    'padding': '15px',
                    'backgroundColor': '#ffffff',
                    'border': '1px solid #cccccc',
                    'borderRadius': '4px',
                    'marginBottom': '20px'
                }
            ),
            
            # Graph
            dcc.Graph(
                id='analyze-graph',
                style={
                    'backgroundColor': '#ffffff'
                }
            ),
            
            # Table
            html.Div(
                id='analyze-table',
                style={
                    'backgroundColor': '#ffffff',
                    'padding': '15px',
                    'border': '1px solid #cccccc',
                    'borderRadius': '4px',
                    'color': '#222222'
                }
            )
            
        ], style={
            'padding': '20px',
            'backgroundColor': '#f9f9f9',
            'borderRadius': '4px'
        })
        
    ], style={
        'backgroundColor': '#ffffff',
        'color': '#222222',
        'padding': '20px',
        'fontFamily': 'Arial, sans-serif'
    })


# Callback to fix dynamically created elements
def fix_text_visibility():
    """
    JavaScript to fix text visibility issues on page load.
    """
    return """
    <script>
    function fixTextVisibility() {
        // Find all elements with white background
        const elements = document.querySelectorAll('[style*="background-color"]');
        
        elements.forEach(el => {
            const bgColor = window.getComputedStyle(el).backgroundColor;
            const textColor = window.getComputedStyle(el).color;
            
            // If background is white and text is also white, fix it
            if (bgColor === 'rgb(255, 255, 255)' && textColor === 'rgb(255, 255, 255)') {
                el.style.color = '#222222';
            }
        });
        
        // Fix input boxes
        const inputs = document.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.style.color = '#222222';
            input.style.backgroundColor = '#ffffff';
            input.style.borderColor = '#cccccc';
        });
        
        // Fix dropdowns
        const dropdowns = document.querySelectorAll('.Select-control, .dropdown');
        dropdowns.forEach(dropdown => {
            dropdown.style.color = '#222222';
            dropdown.style.backgroundColor = '#ffffff';
        });
    }
    
    // Run on page load
    document.addEventListener('DOMContentLoaded', fixTextVisibility);
    
    // Run on Dash updates
    if (window.dash_clientside) {
        window.dash_clientside.clientside_js = window.dash_clientside.clientside_js || {};
        window.dash_clientside.clientside_js.fix_visibility = fixTextVisibility;
    }
    </script>
    """
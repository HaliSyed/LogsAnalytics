#
# Copyright (c) 2023 Salesforce.com, inc.
# All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
# For full license text, see the LICENSE file in the repo root or https://opensource.org/licenses/BSD-3-Clause
#
#
import os
import logging
import dash
import pandas as pd
import plotly.express as px

from dash import html, Input, Output, State, callback, dash_table

from logai.applications.application_interfaces import (
    WorkFlowConfig,
    FeatureExtractorConfig,
    PreprocessorConfig,
    LogParserConfig,
)

from logai.gui.file_manager import FileManager
from logai.gui.demo.log_pattern import LogPattern
from logai.dataloader.openset_data_loader import (
    OpenSetDataLoaderConfig,
    OpenSetDataLoader,
)
from logai.dataloader.data_loader import DataLoaderConfig
from ..pages.utils import create_param_table

log_pattern_demo = LogPattern()
file_manager = FileManager()


def _config_sample():
    config = WorkFlowConfig(
        open_set_data_loader_config=OpenSetDataLoaderConfig(),
        feature_extractor_config=FeatureExtractorConfig(),
        preprocessor_config=PreprocessorConfig(
            custom_delimiters_regex=[":", ",", "=", "\t"]
        ),
        log_parser_config=LogParserConfig(),
    )
    return config


def create_attribute_component(attributes):
    table = dash_table.DataTable(
        id="attribute-table",
        data=[{c: "*" for c in attributes.columns}],
        columns=[
            {"id": c, "name": c, "presentation": "dropdown"} for c in attributes.columns
        ],
        editable=True,
        dropdown={
            c: {
                "options": [{"label": "*", "value": "*"}]
                + [{"label": i, "value": i} for i in attributes[c].unique()]
            }
            for c in attributes.columns
        },
        style_header_conditional=[{"textAlign": "left"}],
        style_cell_conditional=[{"textAlign": "left"}],
    )
    return html.Div(children=[table, html.Div(id="table-dropdown-container")])


@callback(
    Output("attribute-name-options", "options"),
    Output("attribute-name-options", "value"),
    [
        Input(component_id="log-type-select", component_property="value"),
        Input(component_id="file-select", component_property="value"),
    ],
)
def get_attributes(log_type, selected_file):
    # For Custom log type with CSV/TSV/JSON files, detect attributes from file
    if log_type and log_type.lower() == "custom" and selected_file:
        try:
            file_path = os.path.join(file_manager.base_directory, selected_file)
            
            # Try to read as CSV first (most common)
            try:
                df = pd.read_csv(file_path)
            except:
                try:
                    df = pd.read_table(file_path)
                except:
                    df = pd.read_json(file_path)
            
            # Return column names as attributes
            attributes = df.columns.tolist()
            if attributes:
                options = [{"label": str(c), "value": str(c)} for c in attributes]
                values = [str(c) for c in attributes]  # Auto-select all attributes
                return options, values
        except Exception as e:
            print(f"Error detecting attributes from file: {e}")
            return [], []
    
    # For predefined log types, use existing logic
    if log_type and log_type.lower() == "custom":
        return [], []

    try:
        config = OpenSetDataLoaderConfig(
            dataset_name=log_type,
        )
        data_loader = OpenSetDataLoader(config)
        dl_config = data_loader.dl_config
        attributes = dl_config.dimensions.get("attributes")

        if attributes is None:
            return [], []

        options = [{"label": str(c), "value": str(c)} for c in attributes]
        values = [str(c) for c in attributes]
        return options, values
    except Exception as e:
        print(f"Error loading attributes for {log_type}: {e}")
        return [], []


@callback(
    Output("attribute-options", "children"),
    Output("pattern_exception_modal", "is_open"),
    Output("pattern_exception_modal_content", "children"),
    [
        Input("pattern-btn", "n_clicks"),
        Input("pattern_exception_modal_close", "n_clicks"),
    ],
    [
        State("log-type-select", "value"),
        State("attribute-name-options", "value"),
        State("file-select", "value"),
        State("parsing-algo-select", "value"),
        State("parsing-param-table", "children"),
    ],
)
def click_run(
    btn_click, modal_close, log_type, attributes, filename, parsing_algo, param_table
):
    ctx = dash.callback_context
    try:
        if ctx.triggered:
            prop_id = ctx.triggered[0]["prop_id"].split(".")[0]
            if prop_id == "pattern-btn":
                # Validate file is selected
                if not filename:
                    return (
                        html.Div(),
                        True,
                        "No file selected. Please select a log file from the 'Log File' dropdown.",
                    )
                
                # Validate that attributes are selected (or auto-select all if none selected)
                if not attributes or len(attributes) == 0:
                    return (
                        html.Div(),
                        True,
                        "No attributes selected. Please select at least one attribute from the 'Attributes' dropdown, or ensure the file format is correctly set.",
                    )
                
                telemetry_types = {"teltonika", "ruptela", "avl"}
                if log_type and log_type.lower() in telemetry_types:
                    return (
                        html.Div(),
                        True,
                        "Telemetry (Teltonika/Ruptela/AVL) logs are mixed/binary and need preprocessing first. "
                        "Use the Telemetry Parser tab or preprocess to JSON before running DRAIN/IPLoM/AEL.",
                    )
                # TODO: Build WorkFlowConfig
                file_path = os.path.join(file_manager.base_directory, filename)
                
                # Extract parameter data from the DataTable
                # param_table is the children property of the Div with id="parsing-param-table"
                param_data = []
                if param_table:
                    # Handle both list (children) and single component cases
                    data_table = param_table[0] if isinstance(param_table, list) else param_table
                    
                    # Get the data from the DataTable dict representation
                    if isinstance(data_table, dict) and "props" in data_table:
                        param_data = data_table["props"].get("data", [])
                
                params = log_pattern_demo.parse_parameters(
                    param_info=log_pattern_demo.get_parameter_info(parsing_algo),
                    params={
                        p["Parameter"]: p["Value"]
                        for p in param_data
                        if p.get("Parameter")
                    },
                )

                config = _config_sample()
                
                # For Custom log type with CSV files, use DataLoaderConfig with proper dimensions
                if log_type and log_type.lower() == "custom" and attributes:
                    # Read the CSV to get all column names
                    import pandas as pd
                    df = pd.read_csv(file_path, header=0, nrows=1)
                    all_columns = list(df.columns)
                    attr_list = list(attributes)
                    
                    # Body columns are all columns that are NOT selected as attributes
                    body_columns = [col for col in all_columns if col not in attr_list]
                    
                    # If no body columns remain, use all columns as body
                    if not body_columns:
                        body_columns = all_columns
                    
                    # Create a DataLoaderConfig for custom CSV files
                    config.data_loader_config = DataLoaderConfig(
                        filepath=file_path,
                        log_type="csv",
                        dimensions={
                            "timestamp": [],
                            "body": body_columns,  # Columns NOT selected as attributes
                            "attributes": attr_list,  # User's selected attributes
                            "span_id": []
                        },
                        reader_args={
                            "sep": ",",
                            "header": 0,
                            "on_bad_lines": "skip"
                        }
                    )
                    # Don't use open_set_data_loader_config for custom files
                    config.open_set_data_loader_config = None
                else:
                    # For predefined log types, use open_set_data_loader_config
                    config.open_set_data_loader_config.filepath = file_path
                    config.open_set_data_loader_config.dataset_name = log_type

                config.log_parser_config.parsing_algorithm = parsing_algo

                config_class = log_pattern_demo.get_config_class(parsing_algo)
                config.log_parser_config.parsing_algo_params = config_class.from_dict(
                    params
                )

                log_pattern_demo.execute_auto_parsing(config)
                
                # Get parsed attributes after parsing
                parsed_attributes = log_pattern_demo.get_attributes()
                
                # Check if parsing succeeded and returned attributes
                if parsed_attributes is None:
                    return (
                        html.Div(),
                        True,
                        "Parsing failed: No attributes extracted from log file. "
                        "Please verify the CSV file format is correct and has data.",
                    )
                
                # Filter attributes to only selected ones
                try:
                    filtered_attrs = parsed_attributes[attributes]
                except KeyError as e:
                    return (
                        html.Div(),
                        True,
                        f"Selected attribute '{e}' not found in parsed results. "
                        "Please ensure all attributes exist in the log file.",
                    )
                except Exception as e:
                    return (
                        html.Div(),
                        True,
                        f"Error filtering attributes: {str(e)}",
                    )
                
                return (
                    create_attribute_component(filtered_attrs),
                    False,
                    "",
                )
            elif prop_id == "pattern_exception_modal_close":
                return html.Div(), False, ""
        else:
            return html.Div(), False, ""
    except Exception as error:
        return html.Div(), True, str(error)


@callback(Output("log-patterns", "children"), [Input("summary-scatter", "clickData")])
def update_log_pattern(data):
    if data is not None:
        res = data["points"][0]["customdata"]

        return html.Div(
            children=[html.B(res)],
            style={
                "width": "100 %",
                "display": "in-block",
                "align-items": "left",
                "justify-content": "left",
            },
        )
    else:
        return html.Div()


@callback(
    Output("log-dynamic-lists", "children"), [Input("summary-scatter", "clickData")]
)
def update_dynamic_lists(data):
    if data is not None:
        df = log_pattern_demo.get_dynamic_parameter_list(
            data["points"][0]["customdata"]
        )
        df["values"] = df["values"].apply(lambda x: ", ".join(set(filter(None, x))))
        df = df.rename(
            columns={"position": "Position", "value_counts": "Count", "values": "Value"}
        )
        columns = [{"name": c, "id": c} for c in df.columns]
        return dash_table.DataTable(
            data=df.to_dict("records"),
            columns=columns,
            style_table={"overflowX": "scroll"},
            style_cell={"max-width": "900px", "textAlign": "left"},
            editable=False,
            row_selectable="multi",
            sort_action="native",
            sort_mode="multi",
            column_selectable="single",
        )
    else:
        return dash_table.DataTable()


@callback(
    Output("select-loglines", "children"), [Input("summary-scatter", "clickData")]
)
def update_logline(data):
    if data is not None:
        try:
            df = log_pattern_demo.get_log_lines(data["points"][0]["customdata"])
            if df.empty:
                return dash_table.DataTable(
                    data=[],
                    columns=[],
                    style_table={"overflowX": "scroll"},
                )
            columns = [{"name": c, "id": c} for c in df.columns]
            return dash_table.DataTable(
                data=df.to_dict("records"),
                columns=columns,
                style_table={"overflowX": "scroll"},
                style_cell={
                    "max-width": "900px",
                    "textAlign": "left",
                },
                editable=True,
                row_selectable="multi",
                sort_action="native",
                sort_mode="multi",
                column_selectable="single",
                page_action="native",
                page_size=20,
                page_current=0,
            )
        except Exception as e:
            logging.error(f"Error updating loglines: {str(e)}")
            return dash_table.DataTable(
                data=[{"Error": f"Failed to load loglines: {str(e)}"}],
                columns=[{"name": "Error", "id": "Error"}],
            )
    else:
        return dash_table.DataTable()


@callback(
    Output("summary-scatter", "figure"),
    [Input("attribute-table", "data")],
)
def update_summary_graph(data):
    attribute = []
    for c in data:
        for k, v in c.items():
            if not v == "*":
                attribute.append({k: v})

    scatter_df = log_pattern_demo.summary_graph_df(attribute)
    if scatter_df is None or scatter_df.empty:
        return px.bar(title="No data parsed. Please load a supported log file.")

    fig = px.bar(
        scatter_df,
        x="order",
        y="counts",
        labels={"order": "log pattern", "counts": "Occurrence (Log Scale)"},
        hover_name=scatter_df.index.values,
    )
    fig.update_traces(customdata=scatter_df.index.values)

    fig.update_yaxes(type="log")

    fig.update_layout(margin={"l": 40, "b": 40, "t": 10, "r": 0}, hovermode="closest")
    return fig


@callback(
    Output("pattern-time-series", "figure"),
    [Input("summary-scatter", "clickData"), Input("time-interval", "value")],
    prevent_initial_call=True,
)
def update_y_timeseries(data, interval):
    if not data or "points" not in data or not data["points"]:
        return create_time_series(
            pd.DataFrame(columns=["timestamp", "count"]),
            "Linear",
            "Trend of Occurrence",
        )
    if log_pattern_demo.result_table is None or log_pattern_demo.result_table.empty:
        return create_time_series(
            pd.DataFrame(columns=["timestamp", "count"]),
            "Linear",
            "No parsed data available",
        )
    
    result_df = log_pattern_demo.result_table
    
    # Check if required columns exist
    if "parsed_logline" not in result_df.columns:
        return create_time_series(
            pd.DataFrame(columns=["timestamp", "count"]),
            "Linear",
            "No 'parsed_logline' column found in results",
        )
    if "timestamp" not in result_df.columns:
        return create_time_series(
            pd.DataFrame(columns=["timestamp", "count"]),
            "Linear",
            "No 'timestamp' column found in results",
        )
    
    interval_map = {0: "1s", 1: "1min", 2: "1h", 3: "1d"}
    pattern = data["points"][0]["customdata"]
    freq = interval_map[interval]
    
    dff = result_df[result_df["parsed_logline"] == pattern][
        ["timestamp", "parsed_logline"]
    ]

    ts_df = (
        dff[["timestamp", "parsed_logline"]]
        .groupby(pd.Grouper(key="timestamp", freq=freq, offset=0, label="right"))
        .size()
        .reset_index(name="count")
    )

    title = "Trend of Occurrence at Freq({})".format(freq)
    return create_time_series(ts_df, "Linear", title)


def create_time_series(dff, axis_type, title):
    fig = px.scatter(
        dff,
        x="timestamp",
        y="count",
        labels={"count": "Occurrence", "timstamp": "Time"},
        title=title,
    )

    fig.update_traces(mode="lines+markers")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(type="linear" if axis_type == "Linear" else "log")
    fig.update_layout(margin={"l": 20, "b": 30, "r": 10, "t": 30})
    return fig


@callback(
    Output("log-summarization-summary", "children"),
    [
        Input("attribute-table", "data"),
    ],
)
def summary(data):
    if len(data) > 0 and log_pattern_demo.result_table is not None:
        result_table = log_pattern_demo.result_table
        total_loglines = result_table.shape[0]
        
        # Handle missing 'parsed_logline' column gracefully
        if "parsed_logline" in result_table.columns:
            total_log_patterns = len(result_table["parsed_logline"].unique())
        else:
            total_log_patterns = 0

        return html.Div(
            [
                html.P("Total Number of Loglines: {}".format(total_loglines)),
                html.P("Total Number of Log Patterns: {}".format(total_log_patterns)),
            ]
        )
    else:
        return html.Div(
            [
                html.P("Total Number of Loglines: "),
                html.P("Total Number of Log Patterns: "),
            ]
        )


@callback(
    Output("parsing-param-table", "children"), Input("parsing-algo-select", "value")
)
def select_parsing_algorithm(algorithm):
    param_info = log_pattern_demo.get_parameter_info(algorithm)
    param_table = create_param_table(param_info)
    return param_table

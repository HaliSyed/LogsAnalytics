#
# Copyright (c) 2023 Salesforce.com, inc.
# All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
# For full license text, see the LICENSE file in the repo root or https://opensource.org/licenses/BSD-3-Clause
#
#
import dash
import dash_bootstrap_components as dbc
from dash import dcc, html, Input, Output, callback

import logai.gui.pages.home as home
import logai.gui.pages.how_it_works as how_it_works
import logai.gui.pages.features_page as features_page
import logai.gui.pages.data_types as data_types
import logai.gui.pages.architecture_page as architecture_page
import logai.gui.pages.analyze as analyze
import logai.gui.pages.telemetry_page as telemetry_page
import logai.gui.pages.insights_page as insights_page
import logai.gui.pages.api_docs as api_docs
import logai.gui.pages.about_page as about_page
import logai.gui.pages.avl_strategy as avl_strategy
import logai.gui.pages.config as config_page
import logai.gui.pages.env_setup as env_page
import logai.gui.pages.db_source as db_source
from logai.gui.pages.layouts import navbar
from logai.gui.callbacks import (
    pattern,
    anomaly_detection,
    clustering,
    utils,
    config,
    env_setup,
    analyze_shell,
    telemetry_parser,
)


app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
    title="LogAI",
)
server = app.server
app.config["suppress_callback_exceptions"] = True


@callback(Output("page-content", "children"), [Input("url", "pathname")])
def display_page(pathname):
    if pathname in (None, "/"):
        return home.layout
    if pathname == "/how-it-works":
        return how_it_works.layout
    if pathname == "/features":
        return features_page.layout
    if pathname == "/data-types":
        return data_types.layout
    if pathname == "/architecture":
        return architecture_page.layout
    if pathname == "/avl-strategy":
        return avl_strategy.layout
    if pathname == "/analyze":
        return analyze.layout()
    if pathname == "/telemetry":
        return telemetry_page.layout()
    if pathname == "/insights":
        return insights_page.layout
    if pathname == "/api-docs":
        return api_docs.layout
    if pathname == "/about":
        return about_page.layout
    if pathname == "/config":
        return config_page.layout
    if pathname == "/env":
        return env_page.layout()
    if pathname == "/db-source":
        return db_source.layout()
    return home.layout


app.layout = dbc.Container(
    [
        dcc.Location(id="url", refresh=False),
        navbar(),
        dbc.Container(id="page-content", fluid=True, className="pt-3"),
    ],
    fluid=True,
)


if __name__ == "__main__":
    app.run(debug=False)

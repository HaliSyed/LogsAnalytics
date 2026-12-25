#
# Copyright (c) 2023 Salesforce.com, inc.
# All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
# For full license text, see the LICENSE file in the repo root or https://opensource.org/licenses/BSD-3-Clause
#
#
import os
import base64
from dash import html
from urllib.parse import quote as urlquote


class FileManager:
    def __init__(self, directory=None):
        # Allow overriding via env for easier access to existing log folders.
        env_dir = os.environ.get("LOGAI_DATA_DIR")
        if directory is None:
            if env_dir:
                self.directory = env_dir
            else:
                # Default: a "testlogs" folder in the user's home directory
                self.directory = os.path.join(os.path.expanduser("~"), "logai-data", "testlogs")
        else:
            self.directory = directory

        if not os.path.exists(self.directory):
            os.makedirs(self.directory)

    def save_file(self, name, content):
        data = content.encode("utf8").split(b";base64,")[1]
        with open(os.path.join(self.directory, name), "wb") as fp:
            fp.write(base64.decodebytes(data))

    def uploaded_files(self):
        """Return list of uploaded files"""
        if not os.path.exists(self.directory):
            return []
        return os.listdir(self.directory)

    def file_download_link(self, filename):
        location = "/download/{}".format(urlquote(filename))
        return html.A(filename, href=location)

    @property
    def base_directory(self):
        return self.directory

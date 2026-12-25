#!/usr/bin/env python3
"""
Repro script to run AutoLogSummarization against a small CSV and a dmesg-like file.
Creates temporary files and runs the workflow to capture any exceptions/tracebacks.

Usage (from repo root):
    .venv/bin/python scripts/repro_custom_run.py

This script prints full tracebacks and a short success message on completion.
"""
import traceback
import tempfile
import os
from pathlib import Path

from logai.applications.application_interfaces import WorkFlowConfig
from logai.dataloader.data_loader import DataLoaderConfig
from logai.information_extraction.log_parser import LogParserConfig
from logai.applications.auto_log_summarization import AutoLogSummarization


def run_workflow_for_file(fpath, log_type="csv", reader_args=None):
    try:
        print(f"\n=== Running workflow for file: {fpath} (log_type={log_type}) ===")
        data_loader_cfg = DataLoaderConfig(filepath=str(fpath), log_type=log_type, reader_args=(reader_args or {}))
        wf = WorkFlowConfig(data_loader_config=data_loader_cfg, log_parser_config=LogParserConfig())
        app = AutoLogSummarization(wf)
        app.execute()
        print("Workflow completed. Parsed rows:", len(app.parsing_results))
    except Exception:
        print("Exception while running workflow:")
        traceback.print_exc()


def main():
    # Create a temporary CSV file
    csv_content = "col1,col2\nhello world,foo bar\nanother line,baz qux\n"
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode="w") as tmp_csv:
        tmp_csv.write(csv_content)
        tmp_csv.flush()
        csv_path = tmp_csv.name

    # Create a temporary dmesg-like file
    # The expected log_format we will provide is: "[<secs>] <msg>"
    dmesg_lines = ["[  1.234] kernel: initialized\n", "[ 10.500] usb device connected\n"]
    with tempfile.NamedTemporaryFile(delete=False, suffix=".log", mode="w") as tmp_dmesg:
        tmp_dmesg.writelines(dmesg_lines)
        tmp_dmesg.flush()
        dmesg_path = tmp_dmesg.name

    try:
        # Run CSV case
        run_workflow_for_file(csv_path, log_type="csv", reader_args={})

        # Run dmesg case with a reader_args log_format matching the sample
        run_workflow_for_file(dmesg_path, log_type="dmesg", reader_args={"log_format": "[<secs>] <msg>"})

    finally:
        # Cleanup
        for p in (csv_path, dmesg_path):
            try:
                os.unlink(p)
            except Exception:
                pass


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Lightweight repro that only exercises FileDataLoader.load_data to avoid heavy analysis deps.
Creates temporary CSV and dmesg-like files and runs the FileDataLoader on them.
"""
import traceback
import tempfile
import os

from logai.dataloader.data_loader import DataLoaderConfig, FileDataLoader


def run_loader_for_file(fpath, log_type="csv", reader_args=None):
    try:
        print(f"\n--- File: {fpath} (log_type={log_type}) ---")
        cfg = DataLoaderConfig(filepath=str(fpath), log_type=log_type, reader_args=(reader_args or {}))
        loader = FileDataLoader(cfg)
        lr = loader.load_data()
        # Print a short summary of returned LogRecordObject fields
        attrs = []
        for field in ['body', 'timestamp', 'attributes', 'span_id', 'labels']:
            v = getattr(lr, field, None)
            if v is None:
                attrs.append(f"{field}=None")
            else:
                try:
                    attrs.append(f"{field}=rows:{len(v)} cols:{getattr(v, 'shape', 'N/A')}")
                except Exception:
                    attrs.append(f"{field}=present")
        print("Load success: ", ", ".join(attrs))
    except Exception:
        print("Exception while loading file:")
        traceback.print_exc()


def main():
    csv_content = "col1,col2\nhello world,foo bar\nanother line,baz qux\n"
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode="w") as tmp_csv:
        tmp_csv.write(csv_content)
        tmp_csv.flush()
        csv_path = tmp_csv.name

    dmesg_lines = ["[  1.234] kernel: initialized\n", "[ 10.500] usb device connected\n"]
    with tempfile.NamedTemporaryFile(delete=False, suffix=".log", mode="w") as tmp_dmesg:
        tmp_dmesg.writelines(dmesg_lines)
        tmp_dmesg.flush()
        dmesg_path = tmp_dmesg.name

    try:
        run_loader_for_file(csv_path, log_type="csv", reader_args={})
        run_loader_for_file(dmesg_path, log_type="dmesg", reader_args={"log_format": "[<secs>] <msg>"})
    finally:
        for p in (csv_path, dmesg_path):
            try:
                os.unlink(p)
            except Exception:
                pass

if __name__ == '__main__':
    main()

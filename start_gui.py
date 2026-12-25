#!/usr/bin/env python3
"""
Start script for the LogAI GUI (Python wrapper).

This script mirrors the behavior of `start_gui.sh` but runs from Python so
it's easier to call on systems where a shell wrapper is inconvenient.

It sets a few environment variables useful to the app and then invokes
the `gui.application` module (which contains its own waitress/dev-server
fallback logic).

Usage:
  python3 start_gui.py [--host HOST] [--port PORT]

"""
import os
import sys
import argparse
from pathlib import Path


def _patch_dataclass_slots():
    """Patch dataclasses to support slots parameter for Python 3.10+.
    
    scikit-learn and other libraries use @dataclass(slots=True) which isn't
    supported in Python 3.11's standard dataclasses. This patches it to be
    compatible.
    """
    import dataclasses
    
    # Store the original dataclass decorator
    _original_dataclass = dataclasses.dataclass
    
    def _patched_dataclass(cls=None, /, **kwargs):
        """Wrapper that removes unsupported 'slots' parameter."""
        # Remove 'slots' if it exists in kwargs
        kwargs.pop('slots', None)
        
        # Call the original with remaining kwargs
        if cls is None:
            # Being used as @dataclass(...)
            return _original_dataclass(**kwargs)
        else:
            # Being used as @dataclass
            return _original_dataclass(cls, **kwargs)
    
    # Replace the dataclass decorator
    dataclasses.dataclass = _patched_dataclass


def _activate_venv():
    """Detect and activate the virtualenv by modifying sys.path."""
    this_dir = Path(__file__).resolve().parent
    
    # Check for common venv locations
    venv_paths = [
        this_dir / ".venv311",
        this_dir / ".venv",
        this_dir / "venv",
        this_dir / "logai" / ".venv311",
        this_dir / "logai" / ".venv",
        this_dir / "logai" / "venv",
    ]

    venv_path = None
    for p in venv_paths:
        if (p / "bin" / "python").exists() or (p / "bin" / "python3").exists():
            venv_path = p
            break

    if venv_path:
        # Add venv site-packages to sys.path
        lib_python_versions = list((venv_path / "lib").glob("python*"))
        if lib_python_versions:
            site_packages = lib_python_versions[0] / "site-packages"
            if site_packages.exists():
                # Remove empty string from sys.path which represents current directory
                sys.path = [p for p in sys.path if p != '']
                # Insert site-packages at beginning, NOT current directory
                sys.path.insert(0, str(site_packages))
                print(f"[INFO] Using virtualenv: {venv_path}")
                return True
    
    print("[WARN] No virtualenv detected. Using system Python (may fail if dependencies not installed).")
    return False


def _fix_typing_issue():
    """Fix Werkzeug/Dash typing compatibility issue with Python 3.11.
    
    This monkeypatches the typing module to add _ClassVar which was removed
    in Python 3.12 but some older versions of Werkzeug/Dash still expect it.
    """
    import typing
    if not hasattr(typing, '_ClassVar'):
        try:
            from typing_extensions import ClassVar
            typing._ClassVar = ClassVar
        except ImportError:
            # Fallback: create a dummy ClassVar
            class _DummyClassVar:
                def __class_getitem__(cls, item):
                    return item
            typing._ClassVar = _DummyClassVar


def _fix_attrs_slots_issue():
    """Fix attrs dataclass slots compatibility issue.
    
    Python 3.10+ attrs supports slots=True, but this can cause issues.
    We patch the attrs.dataclass to handle this gracefully.
    """
    try:
        import attr
        import inspect
        
        # Store the original dataclass decorator
        _original_dataclass = attr.dataclass
        
        def _patched_dataclass(*args, **kwargs):
            """Wrapper that removes unsupported 'slots' parameter."""
            # Remove 'slots' if it exists in kwargs
            kwargs.pop('slots', None)
            return _original_dataclass(*args, **kwargs)
        
        # Replace the dataclass decorator
        attr.dataclass = _patched_dataclass
        
    except Exception as e:
        import logging
        logging.warning(f"Could not patch attrs.dataclass: {e}")


def _print_banner(host, port):
    RED = "\033[91m"
    BLUE = "\033[94m"
    YELLOW = "\033[93m"
    RESET = "\033[0m"

    print("\n" + "=" * 80)
    print("Hello,")
    print(
        "It that this is AI based log and data corelation analytics server built on top of opensource git library and repo by Haider Ali Syed. WARNING:  Its open source also and use it with caution"
    )
    print(" * Serving Flask app 'application'")
    print(" * Debug mode: off")
    print(f"{RED}WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.{RESET}")
    print(f" * Running on http://{host}:{port}")
    print("=" * 80 + "\n")


def main(argv=None):
    # CRITICAL: Patch dataclasses BEFORE any imports that use slots=True
    _patch_dataclass_slots()
    
    # Get project root BEFORE changing directories
    this_dir = os.path.abspath(os.path.dirname(__file__))
    logai_pkg = os.path.join(this_dir, "logai")
    
    # Change to temp directory to avoid numpy source import issues
    os.chdir("/tmp")
    
    parser = argparse.ArgumentParser(description="Start the LogAI GUI application")
    parser.add_argument("--host", default=os.environ.get("DASH_HOST", "127.0.0.1"))
    parser.add_argument("--port", default=os.environ.get("DASH_PORT", "8050"))
    parser.add_argument("--data-dir", default=os.environ.get("LOGAI_DATA_DIR", ""), help="Path to test logs directory")
    parser.add_argument("--db-gateway", default=os.environ.get("DB_GATEWAY_URL", "http://localhost:9000"), help="DB gateway URL")
    args = parser.parse_args(argv or sys.argv[1:])

    # Activate the virtualenv first (before any imports)
    _activate_venv()

    # Fix Python 3.11 typing compatibility issue
    _fix_typing_issue()
    
    # Fix attrs dataclass slots compatibility issue
    _fix_attrs_slots_issue()

    # Set PYTHONPATH so gui module is importable
    if logai_pkg not in sys.path:
        sys.path.insert(0, logai_pkg)

    # Export environment variables consumed by the app
    # Set LOGAI_DATA_DIR with sensible defaults
    if args.data_dir:
        os.environ["LOGAI_DATA_DIR"] = args.data_dir
    else:
        # Default: ~/logai-data/testlogs (created on first use by the file manager)
        os.environ.setdefault(
            "LOGAI_DATA_DIR", os.path.join(os.path.expanduser("~"), "logai-data", "testlogs")
        )
    
    os.environ["DB_GATEWAY_URL"] = args.db_gateway
    os.environ["DASH_HOST"] = args.host
    os.environ["DASH_PORT"] = str(args.port)

    _print_banner(args.host, args.port)

    # Run the Dash/Flask app module. gui.application contains its own
    # logic to prefer waitress when available and otherwise fall back to
    # the Dash development server.
    try:
        import gui.application
        
        # Run the app server
        gui.application.app.run(
            host=args.host,
            port=int(args.port),
            debug=False,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        print(f"\n[ERROR] Failed to start application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

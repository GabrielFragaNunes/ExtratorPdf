from __future__ import annotations

import importlib.metadata
import sys
from pathlib import Path



_real_version = importlib.metadata.version


def _patched_version(distribution_name: str) -> str:
    if distribution_name == "streamlit":
        return "1.58.0"
    try:
        return _real_version(distribution_name)
    except importlib.metadata.PackageNotFoundError:
        return "0.0.0"


importlib.metadata.version = _patched_version

from streamlit.web import bootstrap


def _resource_root() -> Path:
    bundle_dir = getattr(sys, "_MEIPASS", None)
    if bundle_dir:
        return Path(bundle_dir)
    return Path(__file__).resolve().parent


def main() -> None:
    app_path = _resource_root() / "app.py"
    bootstrap.run(
        str(app_path),
        False,
        [],
        {
            "server.headless": True,
            "browser.gatherUsageStats": False,
        },
    )


if __name__ == "__main__":
    main()
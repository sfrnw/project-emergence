"""Hardware, software, and deterministic-seed provenance utilities."""

from __future__ import annotations

import datetime as dt
import importlib.metadata
import json
import os
import platform
import sys
from pathlib import Path
from typing import Any


TRACKED_PACKAGES = [
    "numpy",
    "scipy",
    "networkx",
    "igraph",
    "sympy",
    "pandas",
    "matplotlib",
    "plotly",
    "scikit-learn",
    "streamlit",
    "numba",
    "pytest",
    "requests",
]


def collect_provenance(extra: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return a JSON-serializable snapshot of runtime hardware and software versions."""
    versions: dict[str, str | None] = {}
    for pkg in TRACKED_PACKAGES:
        try:
            versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versions[pkg] = None

    info: dict[str, Any] = {
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "python_version": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "cpu_count_logical": os.cpu_count(),
        "packages": versions,
    }
    if extra:
        info.update(extra)
    return info


def save_json(path: Path, payload: Any) -> None:
    """Atomically write JSON with UTF-8 encoding."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)

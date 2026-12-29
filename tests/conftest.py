"""Shared test settings. Windows otherwise throttles background test runs."""
import os
import tempfile
from pathlib import Path

# Configure before any test imports Numba. Its temporary cache suffix can
# exceed MAX_PATH in nested Windows worktrees, even for short module names.
if os.name == "nt":
    os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(tempfile.gettempdir()) / "nb_cache"))

from emergence.compute import full_speed

full_speed()

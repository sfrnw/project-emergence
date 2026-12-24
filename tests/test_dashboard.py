"""The public page must build its panels and animate them."""
import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_public_dashboard_renders_and_moves():
    done = subprocess.run(["node", str(Path(__file__).with_name("check_dashboard.cjs"))], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr[-2000:]
    assert "smoke test passed" in done.stdout

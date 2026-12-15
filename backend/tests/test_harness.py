"""El harness forma parte de la suite: si el registro de bugs o la lista de funciones mienten,
pytest falla. Ver harness/core/AGENT-WORKFLOW.md."""

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "harness_check.py"


def test_harness_coherente():
    r = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True, check=False)
    assert r.returncode == 0, r.stdout + r.stderr

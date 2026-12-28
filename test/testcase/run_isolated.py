#!/usr/bin/env python3
"""Run one test with a fresh private directory for its protocol files."""
from pathlib import Path
import subprocess
import sys
import tempfile

if __name__ == "__main__":
    exe = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="mpsu-test-") as tmp:
        subprocess.run([str(exe)], cwd=tmp, check=True, timeout=240)

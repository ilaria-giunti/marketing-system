"""Runs the tests of every folder, each one on its own. Run: python3 run_tests.py"""
import subprocess
import sys
from pathlib import Path

folders = sorted(Path(__file__).parent.glob("*/code"))
failed = []
for folder in folders:
    print(f"== {folder.parent.name}", flush=True)
    if subprocess.run([sys.executable, "-m", "unittest"], cwd=folder).returncode:
        failed.append(folder.parent.name)
sys.exit(f"Failed: {', '.join(failed)}" if failed else 0)

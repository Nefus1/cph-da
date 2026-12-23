#!/usr/bin/env python3
"""Pull one registered package into its hub folder using git subtree."""

import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from docassemble.cphda.catalog import TEMPLATES  # noqa: E402


def main():
    branches = {entry["path"]: entry["branch"] for entry in TEMPLATES}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", choices=sorted(branches))
    path = parser.parse_args().path
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        parser.error("Commit or stash local changes first.")
    return subprocess.call([
        "git", "subtree", "pull", "--squash", f"--prefix=templates/{path}",
        "origin", branches[path],
    ], cwd=ROOT)


if __name__ == "__main__":
    sys.exit(main())

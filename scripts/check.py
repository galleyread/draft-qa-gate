#!/usr/bin/env python3
"""Run the same checks as CI, except for external links.

Usage:
    python3 scripts/check.py             run everything
    python3 scripts/check.py --offline   skip markdownlint, which npx downloads

Needs Python 3.9 or later. It also uses shellcheck and npx when they are
installed, and says so when it skips one.
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMP = ROOT / ".tmp"  # ignored by git, removed at the end
MARKDOWNLINT = "markdownlint-cli2@0.25.0"  # keep in step with ci.yml


def main():
    parser = argparse.ArgumentParser(description="Run the repository's checks.")
    parser.add_argument(
        "--offline", action="store_true", help="skip checks that download a tool"
    )
    offline = parser.parse_args().offline

    python = [sys.executable, "-B"]
    checks = [
        ("Skill format", [*python, "scripts/validate-skill.py"]),
        ("Adapters in sync", [*python, "scripts/build-adapters.py", "--check"]),
        ("Relative links", [*python, "scripts/check-links.py"]),
        ("Tests", [*python, "-m", "unittest", "discover", "-s", "tests"]),
        ("Shellcheck", ["shellcheck", "install.sh"]),
        ("Markdown lint", ["npx", "--yes", MARKDOWNLINT]),
    ]

    failed, skipped = [], []
    TEMP.mkdir(exist_ok=True)
    env = {**os.environ, "TMPDIR": str(TEMP)}
    try:
        for name, command in checks:
            print(f"\n== {name}", flush=True)
            if command[0] == "npx" and offline:
                skipped.append(f"{name} (offline)")
                continue
            if shutil.which(command[0]) is None:
                skipped.append(f"{name} ({command[0]} is not installed)")
                continue
            if subprocess.run(command, cwd=ROOT, env=env).returncode:
                failed.append(name)
    finally:
        shutil.rmtree(TEMP, ignore_errors=True)

    print()
    for name in skipped:
        print(f"SKIPPED  {name}")
    for name in failed:
        print(f"FAILED   {name}")
    if not failed:
        print("All checks that ran passed.")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())

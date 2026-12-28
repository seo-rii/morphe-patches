#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Fetch pinned public build dependencies without replacing any existing source."""
import argparse
from pathlib import Path
import subprocess


SOURCES = {
    "morphe-patches-gradle-plugin": "bd6d385debf7d0f5870987483a9467dfdb5e176d",
    "morphe-patches-library": "b963fba952c289152c7a20825f2a991b73423960",
    "morphe-patcher": "b9720eab53db7363d446299af4f37131d8c556fa",
    "ARSCLib": "e016e76dcce891872da34a595b7ea27b524c1c91",
    "smali": "a68ae1212f05b36b47c7dd6c2deac2afe55a0958",
    "libass-jni": "bf543d4df82aa36d99828823744689433b5c7ccc",
    "quackjs-java": "d2c86fc1142e7a8e144c3959d869492e91497f0b",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="New directory outside the source checkout")
    args = parser.parse_args()
    directory = args.directory.resolve()
    directory.mkdir(parents=True, exist_ok=False)
    for name, commit in SOURCES.items():
        destination = directory / name
        subprocess.run(["git", "init", "--quiet", str(destination)], check=True)
        subprocess.run(["git", "-C", str(destination), "remote", "add", "origin",
                        f"https://github.com/MorpheApp/{name}.git"], check=True)
        subprocess.run(["git", "-C", str(destination), "fetch", "--depth=1", "origin", commit], check=True)
        subprocess.run(["git", "-C", str(destination), "checkout", "--detach", "FETCH_HEAD"], check=True)
        actual = subprocess.check_output(["git", "-C", str(destination), "rev-parse", "HEAD"], text=True).strip()
        if actual != commit:
            raise RuntimeError(f"Unexpected public source revision: {name}")
    print(f"Prepared pinned public sources in {directory}")


if __name__ == "__main__":
    main()

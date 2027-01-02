#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Fetch pinned public build dependencies without replacing any existing source."""
import argparse
from pathlib import Path
import subprocess


SOURCES = {
    "morphe-patches-gradle-plugin": "cddd5a9cb6e3311f0c02f9226c23cdc479849766",
    "morphe-patches-library": "20ff4a161fbd3a648786fbe843e42155c75a508d",
    "morphe-patcher": "573a851b978a60c07ab6c1b2948a283e7f0f9421",
    "ARSCLib": "cee82d6692c7f21450c825f1a94818fe6d1d9a0a",
    "smali": "3f70846653d62e7f08ba6803395e36911bb75169",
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

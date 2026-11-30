#!/usr/bin/env python3
"""Build the simulated embedded firmware and stage the artifact."""
import shutil
import subprocess
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FW = ROOT / "firmware"
OUT = ROOT / "build"


def main():
    subprocess.run(["make", "-C", str(FW)], check=True)
    OUT.mkdir(exist_ok=True)
    src = FW / "sensor_node"
    dst = OUT / "sensor_node"
    shutil.copy2(src, dst)
    print(f"built {dst}")


if __name__ == "__main__":
    main()

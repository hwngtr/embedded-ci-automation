#!/usr/bin/env python3
"""Simulate flashing a built firmware artifact to a target device."""
import datetime
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = ROOT / "build" / "sensor_node"
LOG = ROOT / "build" / "flash.log"


def main():
    if not ART.exists():
        raise SystemExit("no artifact; run build.py first")
    LOG.write_text(f"{datetime.datetime.now().isoformat()} flashed {ART} (simulated)\n")
    print("flash simulated:", ART)


if __name__ == "__main__":
    main()

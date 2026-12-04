#!/usr/bin/env python3
"""Verify firmware checksum, flash to target_slot/, smoke-test, and roll back on failure."""
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build"
ARTIFACT = BUILD_DIR / "sensor_node"
MANIFEST = BUILD_DIR / "manifest.json"
SLOT_DIR = ROOT / "target_slot"
SLOT_BIN = SLOT_DIR / "firmware.bin"
SLOT_BAK = SLOT_DIR / "firmware.bin.bak"


def sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def smoke_test(binary: pathlib.Path, expected_version: str) -> None:
    proc = subprocess.run(
        [str(binary)],
        input="PING\nVERSION\nQUIT\n",
        capture_output=True,
        text=True,
        timeout=5,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"firmware exited with code {proc.returncode}")

    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    expected = ["PONG", f"FW_VER {expected_version}", "BYE"]
    if lines != expected:
        raise RuntimeError(f"smoke test mismatch: got {lines}, expected {expected}")


def flash(artifact: pathlib.Path = ARTIFACT, manifest_path: pathlib.Path = MANIFEST, slot_dir: pathlib.Path = SLOT_DIR) -> None:
    if not manifest_path.exists() or not artifact.exists():
        raise SystemExit("missing build artifact or manifest.json; run scripts/build.py first")

    manifest = json.loads(manifest_path.read_text())
    actual_sha = sha256_file(artifact)
    if actual_sha != manifest["sha256"]:
        raise SystemExit(
            f"checksum mismatch: expected {manifest['sha256']}, got {actual_sha}"
        )

    slot_dir.mkdir(exist_ok=True)
    slot_bin = slot_dir / "firmware.bin"
    slot_bak = slot_dir / "firmware.bin.bak"
    slot_tmp = slot_dir / "firmware.bin.tmp"

    had_previous = slot_bin.exists()
    if had_previous:
        shutil.copy2(slot_bin, slot_bak)

    shutil.copy2(artifact, slot_tmp)
    os.replace(slot_tmp, slot_bin)

    try:
        smoke_test(slot_bin, manifest["version"])
    except Exception as exc:
        if had_previous and slot_bak.exists():
            os.replace(slot_bak, slot_bin)
            print(f"smoke test failed ({exc}); rolled back to previous firmware", file=sys.stderr)
        else:
            slot_bin.unlink(missing_ok=True)
            print(f"smoke test failed ({exc}); removed bad firmware", file=sys.stderr)
        raise SystemExit(1)

    print(f"flashed and verified {slot_bin} (version={manifest['version']})")


if __name__ == "__main__":
    flash()

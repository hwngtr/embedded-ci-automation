#!/usr/bin/env python3
"""Clean-build the simulated firmware, stage the artifact, and write manifest.json."""
import datetime
import hashlib
import json
import pathlib
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
FW_DIR = ROOT / "firmware"
BUILD_DIR = ROOT / "build"
ARTIFACT = BUILD_DIR / "sensor_node"
MANIFEST = BUILD_DIR / "manifest.json"


def get_git_sha() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    return "dev"


def sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    version = get_git_sha()
    subprocess.run(
        ["make", "-C", str(FW_DIR), "clean", "all", f"FW_VERSION={version}"],
        check=True,
    )

    BUILD_DIR.mkdir(exist_ok=True)
    shutil.copy2(FW_DIR / "sensor_node", ARTIFACT)

    manifest = {
        "artifact": ARTIFACT.name,
        "version": version,
        "sha256": sha256_file(ARTIFACT),
        "built_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"built {ARTIFACT} (version={version}, sha256={manifest['sha256'][:12]}...)")


if __name__ == "__main__":
    main()

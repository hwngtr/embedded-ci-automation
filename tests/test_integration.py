#!/usr/bin/env python3
"""Integration tests for the built sensor_node artifact and flash workflow.

Does NOT compile firmware: enforces 'build once, test the exact artifact'.
Writes a JUnit XML report to build/test-results.xml for Jenkins / CI dashboards.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import flash  # noqa: E402

BUILD_DIR = ROOT / "build"
ARTIFACT = BUILD_DIR / "sensor_node"
MANIFEST = BUILD_DIR / "manifest.json"
JUNIT_OUT = BUILD_DIR / "test-results.xml"


class TestEmbeddedIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not ARTIFACT.exists() or not MANIFEST.exists():
            raise AssertionError(
                "Missing build artifact or manifest.json; run 'python3 scripts/build.py' first."
            )
        cls.manifest = json.loads(MANIFEST.read_text())

    def send_commands(self, *commands: str) -> list[str]:
        payload = "\n".join(commands) + "\n"
        proc = subprocess.run(
            [str(ARTIFACT)],
            input=payload,
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        return [line.strip() for line in proc.stdout.splitlines() if line.strip()]

    def test_ping_and_version(self) -> None:
        lines = self.send_commands("PING", "VERSION", "QUIT")
        self.assertEqual(lines, ["PONG", f"FW_VER {self.manifest['version']}", "BYE"])

    def test_deadzone_low_clamp(self) -> None:
        lines = self.send_commands("READ 0", "READ 7", "READ 8", "QUIT")
        self.assertEqual(
            lines,
            ["OK ADC=0 PWM=0", "OK ADC=7 PWM=0", "OK ADC=8 PWM=2", "BYE"],
        )

    def test_midpoint(self) -> None:
        lines = self.send_commands("READ 512", "QUIT")
        self.assertEqual(lines, ["OK ADC=512 PWM=128", "BYE"])

    def test_deadzone_high_clamp(self) -> None:
        lines = self.send_commands("READ 1015", "READ 1016", "READ 1023", "QUIT")
        self.assertEqual(
            lines,
            ["OK ADC=1015 PWM=253", "OK ADC=1016 PWM=255", "OK ADC=1023 PWM=255", "BYE"],
        )

    def test_invalid_inputs(self) -> None:
        lines = self.send_commands("READ -1", "READ 2000", "READ abc", "BOGUS", "QUIT")
        self.assertEqual(
            lines,
            [
                "ERR INVALID_ADC",
                "ERR INVALID_ADC",
                "ERR INVALID_ADC",
                "ERR UNKNOWN_CMD",
                "BYE",
            ],
        )

    def test_flash_succeeds_on_valid_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            slot_dir = pathlib.Path(tmp) / "target_slot"
            flash.flash(ARTIFACT, MANIFEST, slot_dir)
            self.assertTrue((slot_dir / "firmware.bin").exists())

    def test_flash_rejects_corrupted_checksum(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = pathlib.Path(tmp)
            bad_bin = tmp_dir / "sensor_node"
            shutil.copy2(ARTIFACT, bad_bin)
            with bad_bin.open("ab") as f:
                f.write(b"corrupted")

            slot_dir = tmp_dir / "target_slot"
            with self.assertRaises(SystemExit) as ctx:
                flash.flash(bad_bin, MANIFEST, slot_dir)
            self.assertIn("checksum mismatch", str(ctx.exception))


def write_junit_xml(result: unittest.TestResult, elapsed: float, path: pathlib.Path) -> None:
    suite = ET.Element(
        "testsuite",
        name="embedded_integration",
        tests=str(result.testsRun),
        failures=str(len(result.failures)),
        errors=str(len(result.errors)),
        time=f"{elapsed:.3f}",
    )
    failed = {test.id(): msg for test, msg in result.failures}
    errored = {test.id(): msg for test, msg in result.errors}

    for test_name in unittest.defaultTestLoader.getTestCaseNames(TestEmbeddedIntegration):
        full_id = f"{TestEmbeddedIntegration.__module__}.TestEmbeddedIntegration.{test_name}"
        case = ET.SubElement(suite, "testcase", classname="TestEmbeddedIntegration", name=test_name)
        if full_id in failed:
            ET.SubElement(case, "failure", message="assertion failed").text = failed[full_id]
        elif full_id in errored:
            ET.SubElement(case, "error", message="error").text = errored[full_id]

    path.parent.mkdir(exist_ok=True)
    ET.ElementTree(suite).write(path, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestEmbeddedIntegration)
    runner = unittest.TextTestRunner(verbosity=2)
    start = time.monotonic()
    res = runner.run(suite)
    write_junit_xml(res, time.monotonic() - start, JUNIT_OUT)
    sys.exit(0 if res.wasSuccessful() else 1)

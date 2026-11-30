import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "build" / "sensor_node"


class TestSensorNode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run(["make", "-C", str(ROOT / "firmware")], check=True)
        (ROOT / "build").mkdir(exist_ok=True)
        shutil.copy2(ROOT / "firmware" / "sensor_node", BIN)

    def run_node(self, *args):
        return subprocess.run([str(BIN), *args], capture_output=True, text=True)

    def test_default_output(self):
        r = self.run_node()
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "SENSOR:512 PWM:128")

    def test_min(self):
        r = self.run_node("0")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "SENSOR:0 PWM:0")

    def test_max(self):
        r = self.run_node("1023")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "SENSOR:1023 PWM:255")

    def test_invalid_input(self):
        r = self.run_node("2000")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("invalid", r.stderr)

    def test_output_format(self):
        r = self.run_node("100")
        self.assertRegex(r.stdout.strip(), r"^SENSOR:\d+ PWM:\d+$")


if __name__ == "__main__":
    unittest.main()

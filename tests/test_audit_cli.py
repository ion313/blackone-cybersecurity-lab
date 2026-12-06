"""CLI regression tests using only temporary local JSON fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AuditCliTests(unittest.TestCase):
    def run_audit(self, fixture=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "policy.json"
            if fixture is not None:
                path.write_text(fixture, encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-B", "-m", "src.audit", str(path)],
                cwd=ROOT, capture_output=True, text=True, check=False, timeout=10,
            )

    def test_clean_policy_returns_success(self):
        fixture = (ROOT / "examples" / "config.json").read_text(encoding="utf-8")
        result = self.run_audit(fixture)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Policy checks passed", result.stdout)

    def test_missing_flags_return_findings(self):
        result = self.run_audit(json.dumps({"debug": False}))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("https_required", result.stdout)
        self.assertNotIn("debug:", result.stdout)

    def test_malformed_json_returns_input_error(self):
        result = self.run_audit("{")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Input error:", result.stderr)

    def test_missing_file_returns_input_error(self):
        result = self.run_audit()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Input error:", result.stderr)

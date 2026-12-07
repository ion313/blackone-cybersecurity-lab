"""CLI regression tests using only temporary local JSON fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AuditCliTests(unittest.TestCase):
    def run_audit(self, fixture=None, *args):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "policy.json"
            if isinstance(fixture, bytes):
                path.write_bytes(fixture)
            elif fixture is not None:
                path.write_text(fixture, encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-B", "-m", "src.audit", str(path), *args],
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

    def test_json_report_distinguishes_findings_and_does_not_echo_values(self):
        result = self.run_audit(
            json.dumps({"debug": "demo-private-value", "secure_cookies": False}),
            "--format", "json",
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertNotIn("demo-private-value", result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual((report["schema_version"], report["status"]), (1, "findings"))
        self.assertEqual(report["findings"][:3], [
            {"key": "debug", "code": "not_boolean", "expected": False},
            {"key": "https_required", "code": "missing", "expected": True},
            {"key": "secure_cookies", "code": "unexpected_value", "expected": True},
        ])

    def test_json_report_success(self):
        fixture = (ROOT / "examples" / "config.json").read_text(encoding="utf-8")
        result = self.run_audit(fixture, "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "schema_version": 1, "status": "passed", "findings": [],
        })

    def test_json_report_invalid_inputs(self):
        for fixture, code in [
            (None, "unreadable_file"), ("{", "invalid_json"),
            ("[]", "not_an_object"), (b"\xff", "invalid_encoding"),
        ]:
            with self.subTest(code=code):
                result = self.run_audit(fixture, "--format", "json")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stderr, "")
                self.assertEqual(json.loads(result.stdout), {
                    "schema_version": 1, "status": "input_error", "findings": [],
                    "error": {"code": code},
                })

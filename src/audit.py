import argparse
import json
import sys
from pathlib import Path

# Illustrative local policy; adapt to the application's architecture.
REQUIRED = {
    "debug": False,
    "https_required": True,
    "secure_cookies": True,
    "httponly_cookies": True,
    "parameterized_queries": True,
}


def audit_details(config):
    """Return ordered findings without echoing original values."""
    if not isinstance(config, dict):
        raise ValueError("Expected a JSON object")
    findings = []
    for key, expected in REQUIRED.items():
        if key not in config:
            code = "missing"
        elif type(config[key]) is not bool:
            code = "not_boolean"
        elif config[key] is not expected:
            code = "unexpected_value"
        else:
            continue
        findings.append({"key": key, "code": code, "expected": expected})
    return findings


def _text(findings):
    return [f"{f['key']}: expected {f['expected']!r}" for f in findings]


def audit(config):
    """Preserve the original human-readable library interface."""
    return _text(audit_details(config))


def _json(status, findings, error=None):
    result = {"schema_version": 1, "status": status, "findings": findings}
    if error:
        result["error"] = {"code": error}
    print(json.dumps(result, ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser(description="Audit a local JSON policy file")
    parser.add_argument("path", type=Path)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    try:
        raw = args.path.read_text(encoding="utf-8")
        config = json.loads(raw)
        findings = audit_details(config)
    except (OSError, ValueError, RecursionError) as exc:
        if isinstance(exc, OSError):
            code, message = "unreadable_file", "could not read the policy file"
        elif isinstance(exc, UnicodeError):
            code, message = "invalid_encoding", "policy must use UTF-8"
        elif isinstance(exc, json.JSONDecodeError):
            code, message = "invalid_json", "expected valid JSON"
        elif isinstance(exc, RecursionError):
            code, message = "nested_input", "policy is nested too deeply"
        else:
            code, message = "not_an_object", "expected a JSON object"
        if args.format == "json":
            _json("input_error", [], code)
        else:
            print(f"Input error: {message}", file=sys.stderr)
        return 2
    if args.format == "json":
        _json("findings" if findings else "passed", findings)
    else:
        print("\n".join(_text(findings)) if findings else "Policy checks passed (not a security guarantee).")
    return int(bool(findings))


if __name__ == "__main__":
    raise SystemExit(main())

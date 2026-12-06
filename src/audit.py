import argparse
import json
from pathlib import Path

# Illustrative local policy; adapt to the application's architecture.
REQUIRED = {
    "debug": False,
    "https_required": True,
    "secure_cookies": True,
    "httponly_cookies": True,
    "parameterized_queries": True,
}

def audit(config):
    if not isinstance(config, dict):
        raise ValueError("Expected a JSON object")
    return [f"{key}: expected {expected!r}" for key, expected in REQUIRED.items()
            if config.get(key) is not expected]

def main():
    parser = argparse.ArgumentParser(description="Audit a local JSON policy file")
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        findings = audit(json.loads(args.path.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Input error: {exc}\n")
    print("\n".join(findings) if findings else "Policy checks passed (not a security guarantee).")
    return int(bool(findings))

if __name__ == "__main__":
    raise SystemExit(main())

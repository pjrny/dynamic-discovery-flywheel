"""Run from the package parent with python -B -m redesign demo."""
import argparse
import json
import unittest
from pathlib import Path

from .protocol import evaluate, plan, stress


def main():
    parser = argparse.ArgumentParser(description="Isolated synthetic dependency graph review")
    parser.add_argument("action", choices=("plan", "demo", "stress", "test"))
    args = parser.parse_args()
    if args.action == "test":
        suite = unittest.defaultTestLoader.loadTestsFromName("redesign.test_redesign")
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    if args.action == "demo":
        registered = json.loads(Path(__file__).with_name("registration.json").read_bytes())
        if plan() != registered:
            parser.error("Registration mismatch. Keep prior evidence and propose a new version.")
    result = {"plan": plan, "demo": evaluate, "stress": stress}[args.action]()
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

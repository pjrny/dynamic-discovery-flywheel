"""Run from the kit root with python -B -m agents demo."""
import argparse
import json
import sys
import unittest

from .engine import brief, demonstrate
from .worker import LIMIT, ROLES, Hold, parse, role_spec


def main():
    parser = argparse.ArgumentParser(description="Synthetic role pipeline. No model, network or ledger.")
    parser.add_argument("action", choices=("demo", "brief", "operator", "catalog", "test"))
    parser.add_argument("--cooperative", action="store_true", help="show a provisional width hint")
    parser.add_argument("--adapter", choices=("local-operator", "structural", "abstain"),
                        default="local-operator", help="offline demo adapter")
    args = parser.parse_args()
    if args.action != "demo" and args.adapter != "local-operator":
        parser.error("--adapter applies to demo only")
    if args.action == "test":
        suite = unittest.defaultTestLoader.loadTestsFromName("agents.test_engine")
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    if args.action == "catalog":
        result = {role: role_spec(role) for role in ROLES}
    elif args.action == "brief":
        result = brief(args.cooperative)
    else:
        if args.action == "operator":
            response = parse(sys.stdin.buffer.read(LIMIT + 1))
        elif args.adapter == "local-operator":
            response = {"challenge": brief(args.cooperative)["challenge"], "transfer": True}
        else:
            response = None
        result = demonstrate(response, args.adapter, args.cooperative)
        result["operator_input"] = "stdin" if args.action == "operator" else "fixture"
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Hold as err:
        print(json.dumps({"state": "held", "reason": str(err), "grade": None}), file=sys.stderr)
        sys.exit(2)

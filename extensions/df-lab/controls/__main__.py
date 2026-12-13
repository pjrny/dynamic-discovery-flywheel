"""Run from the kit root with python -B -m controls test or demo."""
import argparse
import json
import unittest

from .evidence import coverage, movement, scope_check, sequence_check, solver_check
from .predicates import collisions, grid_census


def demonstration():
    path = (3, ((0, 1), (1, 2)))
    triangle = (3, ((0, 1), (1, 2), (0, 2)))
    edge = (3, ((0, 1),))
    return {
        "version": "finite-controls/1.0.0", "synthetic": True,
        "permutations": collisions(),
        "grid": grid_census(),
        "solver": {"timeout": solver_check(2, "timeout"), "impossible": solver_check(2, "infeasible"),
                   "missing": solver_check(3, "optimal"), "zero": solver_check(0, "optimal", 0, ())},
        "sequence": sequence_check((1, 4, 3, 8), "increasing"),
        "coverage": coverage(1, 5, ((1, 2, (1, 4)), (4, 5, (16, 25)))),
        "movement": {"static": movement("flat"), "contradicted": movement("flat", (3, 4), (0, 4))},
        "scope": {"different_answer": scope_check(triangle, path), "same_answer": scope_check(path, edge)},
        "grade": None, "admissions": 0,
    }


def main():
    cli = argparse.ArgumentParser(description="Small finite synthetic controls")
    cli.add_argument("action", choices=("demo", "test"))
    if cli.parse_args().action == "demo":
        print(json.dumps(demonstration(), sort_keys=True, indent=2))
        return 0
    suite = unittest.defaultTestLoader.loadTestsFromName("controls.test_controls")
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())

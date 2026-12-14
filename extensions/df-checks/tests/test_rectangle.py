"""Synthetic-only tests. Run python -I -B tests/test_rectangle.py from the package root."""

from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import unittest
from unittest.mock import patch


path = Path(__file__).resolve().parents[1] / "engine" / "rectangle.py"
spec = spec_from_file_location("integer_rectangle", path)
engine = module_from_spec(spec)
spec.loader.exec_module(engine)

TOY = {"a": 8, "b": 3, "k": 3}
EXPECTED = {
    **TOY, "cutoff": 35, "next": 44,
    "groups": [[11, 1, [[1, 1]]], [20, 1, [[1, 2]]], [35, 2, [[1, 3], [2, 1]]]],
}


def box_oracle(a, b, k):
    """Independent tiny Cartesian box. Require room through the successor."""
    side = 12
    by_key = {}
    for j in range(1, side + 1):
        for i in range(1, side + 1):
            by_key.setdefault(a*i*i + b*j*j, []).append([i, j])
    remain = k
    groups = []
    for key in sorted(by_key):
        if remain <= 0:
            outside = min(a*(side+1)**2+b, a+b*(side+1)**2)
            if outside <= key:
                raise ValueError("tiny fixture box cannot certify successor")
            return {"a": a, "b": b, "k": k, "cutoff": groups[-1][0], "next": key,
                    "groups": groups}
        pairs = sorted(by_key[key])
        groups.append([key, len(pairs), pairs])
        remain -= len(pairs)
    raise ValueError("tiny fixture has no successor")


class PrefixTests(unittest.TestCase):
    def test_known_tie_spans_requested_rank(self):
        self.assertEqual(engine.propose(TOY), EXPECTED)
        self.assertIs(engine.check(TOY, EXPECTED), True)
        self.assertEqual(engine.propose(dict(TOY, k=4)), dict(EXPECTED, k=4))

    def test_first_pair_and_successor(self):
        for a, b in [(100, 1), (1, 100), (100, 100)]:
            req = {"a": a, "b": b, "k": 1}
            r = engine.propose(req)
            self.assertEqual(r["cutoff"], a+b)
            self.assertEqual(r["next"], min(4*a+b, a+4*b))
            self.assertIs(engine.check(req, r), True)

    def test_independent_box(self):
        for a, b in [(8, 3), (3, 8), (37, 37), (1, 99), (100, 1), (7, 11)]:
            for k in range(1, 12):
                with self.subTest(a=a, b=b, k=k):
                    req = dict(a=a, b=b, k=k)
                    r = box_oracle(a, b, k)
                    self.assertEqual(engine.propose(req), r)
                    self.assertIs(engine.check(req, r), True)

    def test_no_swapped_pair_collapse(self):
        req = dict(a=19, b=19, k=2)
        r = engine.propose(req)
        self.assertEqual(r["groups"][-1][1:], [2, [[1, 2], [2, 1]]])
        self.assertIs(engine.check(req, r), True)

    def test_no_regeneration(self):
        with patch.object(engine, "propose", side_effect=AssertionError), \
             patch.object(engine, "heappop", side_effect=AssertionError):
            self.assertIs(engine.check(TOY, EXPECTED), True)

    def test_serialization_and_purity(self):
        args = deepcopy(TOY)
        first = engine.propose(args)
        copy = json.loads(json.dumps(first))
        self.assertIs(engine.check(args, copy), True)
        self.assertEqual(copy, EXPECTED)
        first["groups"].clear()
        self.assertEqual(engine.propose(args), EXPECTED)
        self.assertEqual(args, TOY)

    def test_parameter_limits_without_large_run(self):
        self.assertEqual(engine._parameters(dict(a=100, b=100, k=2048)), (100, 100, 2048))
        invalid = [None, [], {}, dict(TOY, extra=1)]
        for field, bound in (("a", 100), ("b", 100), ("k", 2048)):
            invalid.append({k: v for k, v in TOY.items() if k != field})
            for wrong in [None, True, 0, -1, bound+1, 1.0, "2", 10**40]:
                invalid.append({**TOY, field: wrong})
        for obj in invalid:
            with self.assertRaises(ValueError):
                engine.propose(obj)
            self.assertIs(engine.check(obj, EXPECTED), False)


class RejectionTests(unittest.TestCase):
    def reject(self, receipt):
        self.assertIs(engine.check(TOY, receipt), False)

    def test_header_and_successor(self):
        for field in EXPECTED:
            self.reject({k: v for k, v in EXPECTED.items() if k != field})
        for field in ("a", "b", "k", "cutoff", "next"):
            self.reject({**EXPECTED, field: float(EXPECTED[field])})
            self.reject({**EXPECTED, field: EXPECTED[field]+1})
        for v in [None, {}, [], dict(EXPECTED, other="x"), dict(EXPECTED, next=35)]:
            self.reject(v)

    def test_invalid_shapes_and_integer_aliases(self):
        for invalid in [None, (), [], [None], [[11, 1]], [tuple(EXPECTED["groups"][0])],
                        [[11, True, [[1, 1]]]], [[11, 1, [(1, 1)]]],
                        [[11, 1, [[1]]]], [[11, 1, [[True, 1]]]], [[11, 1, [[1, 1.0]]]],
                        [[11, 1, [[0, 1]]]], [[11, 1, [[1, 10**40]]]], [[11.0, 1, [[1, 1]]]]]:
            self.reject(dict(EXPECTED, groups=invalid))
        for item in ([11, True, [[1, 1]]], [11, 1, [[1.0, 1]]], [11, 1, [[1, True]]],
                     [11.0, 1, [[1, 1]]], [11, 1, [(1, 1)]], [11, 1, [[-1, 1]]]):
            self.reject(dict(EXPECTED, groups=[item]+EXPECTED["groups"][1:]))

    def test_untrusted_large_cutoff_rejected_before_arithmetic(self):
        with patch.object(engine, "_boundary", side_effect=AssertionError):
            self.reject(dict(EXPECTED, cutoff=10**100))
            self.reject(dict(EXPECTED, cutoff=10))

    def test_false_coverage_and_cut_tie(self):
        first, second, tied = EXPECTED["groups"]
        for groups in ([first, tied], [first, second], [first, second, [35, 1, [[1, 3]]]],
                       [first, second, [35, 2, [[1, 3], [1, 3]]]],
                       [first, second, [35, 1, [[1, 3], [2, 1]]]],
                       [first, second, [35, 2, [[1, 3], [2, 2]]]]):
            self.reject(dict(EXPECTED, groups=groups))

    def test_canonical_order(self):
        first, second, tied = EXPECTED["groups"]
        self.reject(dict(EXPECTED, groups=[second, first, tied]))
        self.reject(dict(EXPECTED, groups=[first, second, [35, 2, list(reversed(tied[2]))]]))
        self.reject(dict(EXPECTED, groups=[first, second, [35, 1, [[1, 3]]], [35, 1, [[2, 1]]]]))

    def test_rank_binds_cutoff(self):
        # An otherwise complete valid prefix for a different request must still fail.
        for k in [2, 5]:
            self.reject(dict(box_oracle(8, 3, k), k=3))

    def test_oversampled_triangle(self):
        # Artificial triangular sample misses lower keys and retains one side of a tie.
        triangle = sorted((8*i*i+3*j*j, i, j) for i in range(1, 6) for j in range(1, i+1))
        mutated = [[key, 1, [[i, j]]] for key, i, j in triangle[:3]]
        self.reject(dict(EXPECTED, groups=mutated, cutoff=triangle[2][0], next=triangle[3][0]))


if __name__ == "__main__":
    unittest.main()

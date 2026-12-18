"""Invented tiny inputs only. Run with python -I -B tests/test_greedy.py."""
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
import unittest
from unittest.mock import patch


spec = spec_from_file_location("greedy", Path(__file__).resolve().parents[1] / "engine" / "greedy.py")
greedy = module_from_spec(spec)
spec.loader.exec_module(greedy)


def oracle(seed, cap, terms):
    """Tiny cross-check by exact triples, without marks or bitsets."""
    seq = seed.copy()
    for n in range(seed[-1] + 1, cap + 1):
        if len(seq) == terms:
            break
        if all(y - x != z - y for x,y,z in combinations(seq + [n], 3)):
            seq.append(n)
    if len(seq) == terms:
        return {"prefix": seq, "through": seq[-1], "stop": "terms"}
    return {"prefix": seq, "through": cap, "stop": "cap"}


class TestGreedy(unittest.TestCase):
    def test_tiny_reference(self):
        for seed in ([0], [5], [3, 9], [4, 7, 8], [2, 5, 10, 12]):
            for extra in (0, 1, 3, 7, 13):
                for count in (0, 1, 2, 6):
                    args = dict(seed=seed, cap=seed[-1] + extra, terms=len(seed) + count)
                    with self.subTest(**args):
                        frozen = deepcopy(args)
                        expected = oracle(**args)
                        got = greedy.propose(args)
                        self.assertEqual(got, expected)
                        self.assertIs(greedy.check(args, got), True)
                        self.assertEqual(args, frozen)
                        self.assertEqual(got, expected)
                        self.assertIsNot(got["prefix"], seed)

    def test_reverse_index_regression(self):
        args = dict(seed=[4,7,8], cap=15, terms=9)
        # Inserting 11 makes 2*4-11 = -3. A wrapped write would incorrectly block 13.
        self.assertEqual(args["cap"]+1 + (2*4-11), 13)
        expected = dict(prefix=[4,7,8,11,13], through=15, stop="cap")
        self.assertEqual(oracle(**args), expected)
        self.assertEqual(greedy.propose(args), expected)
        with patch.object(greedy, "propose", side_effect=AssertionError("must verify independently")):
            self.assertIs(greedy.check(args, expected), True)
            self.assertIs(greedy.check(args, dict(expected, prefix=expected["prefix"][:-1])), False)

    def test_seed_gaps_are_preserved(self):
        args = dict(seed=[3,9], cap=10, terms=3)
        result = dict(prefix=[3,9,10], through=10, stop="terms")
        self.assertEqual(greedy.propose(args), result)
        self.assertIs(greedy.check(args, result), True)
        self.assertIs(greedy.check(args, dict(result, prefix=[3,4,10])), False)

    def test_bad_inputs(self):
        valid = dict(seed=[6,7], cap=14, terms=4)
        bad = [None, [], {}, {"seed":[8]}, dict(valid, extra=False),
               dict(valid, seed=[7]*1_501, terms=1_500)]
        for key, values in {
            "seed": ([], (6,7), [False], [6.0], ["7"], [-1], [15], [7,6], [6,6],
                     [3,6,9], [1,2,4,7], [3,5,9,10,12]),
            "cap": (True, 14.0, "14", -1, 6, 200_001),
            "terms": (True, 4.0, "4", 0, 1, 1_501),
        }.items():
            bad.extend(dict(valid, **{key:v}) for v in values)
        for args in bad:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    greedy.propose(args)
                with self.assertRaises(ValueError):
                    greedy.check(args, {})

    def test_incorrect_certificates(self):
        args = dict(seed=[5], cap=14, terms=3)
        good = dict(prefix=[5,6,8], through=8, stop="terms")
        self.assertIs(greedy.check(args, good), True)
        for changed in (None, {}, [], dict(good, extra=1), dict(good, stop="cap"),
                        dict(good, through=8.0), dict(good, through=14),
                        dict(prefix=[5,6], through=14, stop="cap"),
                        dict(prefix=[5,6,7], through=7, stop="terms"),
                        dict(prefix=[5,6,9], through=9, stop="terms"),
                        dict(prefix=[5,7,8], through=8, stop="terms"),
                        dict(prefix=[5,6,8,9], through=9, stop="terms")):
            with self.subTest(changed=changed):
                self.assertIs(greedy.check(args, changed), False)
        for bad in ([], [5,6,6], [6,5,8], [5,6,False], [5,6,8.0], [5,6,15],
                    [5,-2,8], [5,"6",8], (5,6,8)):
            self.assertIs(greedy.check(args, dict(good, prefix=bad)), False)

    def test_zero_tie(self):
        args = dict(seed=[0], cap=0, terms=1)
        good = dict(prefix=[0], through=0, stop="terms")
        self.assertEqual(greedy.propose(args), good)
        self.assertIs(greedy.check(args, good), True)
        self.assertIs(greedy.check(args, dict(good, through=False)), False)
        self.assertIs(greedy.check(args, dict(good, prefix=[False])), False)


if __name__ == "__main__":
    unittest.main()

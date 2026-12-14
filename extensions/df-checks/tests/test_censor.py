"""Stand-alone synthetic tests. No study inputs or native evaluators."""
from copy import deepcopy
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path
import unittest
from unittest.mock import patch

spec = spec_from_file_location("censor", Path(__file__).resolve().parents[1] / "engine/censor.py")
censor = module_from_spec(spec)
spec.loader.exec_module(censor)
propose, check = censor.propose, censor.check


def fixture():
    return {"trials": 6, "cells": [
        [1, 4, 0, 0, 6],
        [2, 6, 0, 6, 0],
        [4, 8, 4, 1, 1],
        [2, 3, 1, 2, 3],
        [2, 1, 6, 0, 0],
    ]}


class Receipts(unittest.TestCase):
    def test_missing_zero_partial_and_reversal(self):
        data = fixture()
        result = propose(data)
        self.assertIs(check(data, result), True)
        self.assertEqual(set(result), {"trials", "cells"})
        rows = result["cells"]
        self.assertEqual([r["axis"] for r in rows], [[1,4],[1,3],[1,2],[2,3],[2,1]])
        self.assertEqual([r["observed"] for r in rows], [None,[0,1],[4,5],[1,3],[1,1]])
        self.assertEqual([r["lower"] for r in rows], [[0,1],[0,1],[2,3],[1,6],[1,1]])
        self.assertEqual([r["upper"] for r in rows], [[1,1],[0,1],[5,6],[2,3],[1,1]])
        self.assertEqual([r["decided"] for r in rows], [0,6,5,3,6])
        for r in rows:
            self.assertEqual(set(r), {"axis","yes","no","capped","decided","observed","lower","upper"})

    def test_all_tiny_binary_completions(self):
        count = 0
        for total in range(1, 6):
            for yes in range(total + 1):
                for no in range(total - yes + 1):
                    missing = total - yes - no
                    data = {"trials": total, "cells": [[1,1,yes,no,missing]]}
                    result = propose(data)
                    row = result["cells"][0]
                    rates = [Fraction(yes + sum(bits), total)
                             for bits in product((0, 1), repeat=missing)]
                    self.assertEqual(Fraction(*row["lower"]), min(rates))
                    self.assertEqual(Fraction(*row["upper"]), max(rates))
                    if no + yes:
                        self.assertEqual(Fraction(*row["observed"]), Fraction(yes, no + yes))
                    else:
                        self.assertIsNone(row["observed"])
                    self.assertIs(check(data, result), True)
                    count += 1
        self.assertEqual(count, 55)

    def test_boundary_sizes_and_exact_axis(self):
        n = 10**30
        data = {"trials":10000, "cells":[[n+i,n,0,0,10000] for i in range(128)]}
        self.assertIs(check(data, propose(data)), True)
        self.assertEqual(propose(data)["cells"][1]["axis"], [n+1,n])
        data["cells"].reverse()
        self.assertRaises(ValueError, propose, data)

    def test_invalid_arguments(self):
        valid = fixture()
        result = propose(valid)
        bad = [None, [], {}, {"cells":valid["cells"]}, dict(valid, unexpected=0)]
        for trials in (True, False, 0, -1, 10001, 6.0, "6", None):
            bad.append(dict(valid, trials=trials))
        for cells in ([], None, {}, tuple(valid["cells"]), [[i+1,1,6,0,0] for i in range(129)],
                      [[1,2,0,0,6],[3,6,1,1,4]], [[2,3,1,5,0],[3,5,2,4,0]]):
            bad.append(dict(valid, cells=cells))
        for cell in (None, (1,2,6,0,0), [], [1,1,6,0], [1,1,6,0,0,0],
                     [0,1,6,0,0], [1,0,6,0,0], [-1,-2,6,0,0], [1,-2,6,0,0],
                     [1,1,7,0,0], [1,1,1,1,1], [1,1,-1,1,6], [1,1,1,-1,6], [1,1,1,6,-1]):
            bad.append(dict(valid, cells=[cell]))
        for pos in range(5):
            for value in (True, "1", 1.0):
                cell = [1,1,1,1,4]
                cell[pos] = value
                bad.append(dict(valid,cells=[cell]))
        for args in bad:
            with self.subTest(args=args):
                self.assertRaises(ValueError, propose, args)
                self.assertIs(check(args, result), False)

    def test_tampered_container_and_order(self):
        data = fixture()
        result = propose(data)
        rows = result["cells"]
        bad = [None, [], {}, dict(result, trials=True), dict(result, trials=6.0),
               dict(result, trials=7), dict(result, score=0)]
        for cells in (None, [], tuple(rows), rows[:-1], rows+[rows[0]], rows[::-1],
                      [rows[0]]*5, [None]+rows[1:], [dict(rows[0],extra=1)]+rows[1:]):
            bad.append(dict(result,cells=cells))
        for forged in bad:
            self.assertIs(check(data, forged), False)

    def test_tampered_cell(self):
        data = fixture()
        result = propose(data)
        for key in result["cells"][0]:
            forged = deepcopy(result)
            del forged["cells"][0][key]
            self.assertIs(check(data, forged), False)
        for key in ("yes", "no", "capped", "decided"):
            for value in (False, 0.0, -1, 7, None):
                forged = deepcopy(result)
                forged["cells"][0][key] = value
                self.assertIs(check(data, forged), False)
        for key in ("axis", "observed", "lower", "upper"):
            for value in (None, [], [0], [0,1,1], [False,1], [1.0,2], [0,0],
                          [1,-2], [-1,2], [9,8], [0,1], [1,1], [1,3], (1,2)):
                forged = deepcopy(result)
                forged["cells"][2][key] = value
                self.assertIs(check(data, forged), False)
            forged = deepcopy(result)
            forged["cells"][2][key] = [x*2 for x in forged["cells"][2][key]]
            self.assertIs(check(data, forged), False)
        forged = deepcopy(result)
        forged["cells"][0]["observed"] = [0,1]
        self.assertIs(check(data, forged), False)
        forged = deepcopy(result)
        forged["cells"][1]["observed"] = None
        self.assertIs(check(data, forged), False)

    def test_check_without_proposal_or_fraction(self):
        data = fixture()
        result = propose(data)
        with patch.object(censor,"propose",side_effect=AssertionError), patch.object(censor,"Fraction",side_effect=AssertionError):
            self.assertIs(check(data, result), True)
            forged = deepcopy(result)
            forged["cells"][3]["upper"] = [1,2]
            self.assertIs(check(data, forged), False)

    def test_no_mutation_or_aliasing(self):
        data = fixture()
        result = propose(data)
        before = deepcopy(result)
        self.assertIs(check(data,result), True)
        self.assertEqual(data, fixture())
        self.assertEqual(result, before)
        result["cells"][0]["axis"][0] = 999
        self.assertEqual(data, fixture())
        self.assertEqual(propose(data), before)


if __name__=="__main__":
    unittest.main()

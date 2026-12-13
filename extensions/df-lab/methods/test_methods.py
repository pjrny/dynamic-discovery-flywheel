"""Only synthetic cases. No downloads, provider calls, stored plans or study inputs."""
import itertools
import json
from fractions import Fraction
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from methods import checked, reference, solve
from methods import design, finite
from methods.design import TrialLog, classify, holm_adjust, paired_exact, pin, preregister


class Finite(unittest.TestCase):
    def test_every_graph_on_five_vertices(self):
        edges = [list(e) for e in itertools.combinations(range(5), 2)]
        for mask in range(1 << len(edges)):
            request = {"vertices": 5, "edges": [e for i, e in enumerate(edges) if mask & (1 << i)]}
            result = checked("matching", request)
            self.assertEqual(result["value"], reference("matching", request))
            self.assertFalse(result["admitted"])

    def test_matching_limits(self):
        self.assertEqual(checked("matching", {"vertices": 0, "edges": []})["value"], [])
        request = {"vertices": 10, "edges": [[a, b] for a in range(3) for b in range(5, 10)]}
        self.assertEqual(len(checked("matching", request)["value"]), 3)

    def test_rectangle_multiplicity_and_axes(self):
        for w, h, k in itertools.product(range(1, 7), range(1, 7), range(1, 13)):
            request = {"width": w, "height": h, "k": k}
            swapped = {**request, "width": h, "height": w}
            modes = checked("rectangle", request)["value"]
            self.assertGreaterEqual(len(modes), k)
            self.assertEqual(sorted([a, j, i] for a, i, j in modes), solve("rectangle", swapped))
        for w, h in ((32, 32), (1, 32), (32, 1)):
            checked("rectangle", {"width": w, "height": h, "k": 32})

    def test_progression_prefixes(self):
        for a, step, tail in itertools.product(range(5), range(1, 8), range(12)):
            request = {"seed": [a, a + step], "ceiling": a + step + tail}
            result = checked("progression", request)["value"]
            self.assertTrue(all(x + z != 2*y for x, y, z in itertools.combinations(result, 3)))
        checked("progression", {"seed": [0], "ceiling": 127})

    def test_destructive_controls(self):
        args = ("matching", {"vertices": 0, "edges": []})
        with patch.object(finite, "solve", return_value=[]):
            self.assertRaisesRegex(ValueError, "candidate control", checked, *args)
        with patch.object(finite, "reference", return_value=[]):
            self.assertRaisesRegex(ValueError, "reference control", checked, *args)
        actual = finite.solve

        def corrupt(name, data):
            return [[0, 1]] if data["vertices"] == 0 else actual(name, data)

        with patch.object(finite, "solve", side_effect=corrupt):
            self.assertRaisesRegex(ValueError, "disagreement", checked, *args)
        self.assertFalse(finite._equal([True], [1]))

    def test_domain_guards(self):
        for name, req in (
            ("matching", {"vertices": 2, "edges": [[0, 1], [1, 0]]}),
            ("matching", {"vertices": 2, "edges": [[0, 0]]}),
            ("matching", {"vertices": 2, "edges": [[0, 2]]}),
            ("matching", {"vertices": 10, "edges": [[1, 2]] * 16}),
            ("matching", {"vertices": 11, "edges": []}),
            ("matching", {"vertices": False, "edges": []}),
            ("rectangle", {"width": True, "height": 1, "k": 2}),
            ("rectangle", {"width": 2, "height": 0, "k": 2}),
            ("rectangle", {"width": 1, "height": 1, "k": 33}),
            ("rectangle", {"width": 1, "height": 1, "k": 2, "answer": 0}),
            ("progression", {"seed": [0, 1, 2], "ceiling": 15}),
            ("progression", {"seed": [2, 1], "ceiling": 15}),
            ("progression", {"seed": [1, 1], "ceiling": 15}),
            ("progression", {"seed": [], "ceiling": 1}),
            ("progression", {"seed": [1.0], "ceiling": 1}),
            ("progression", {"seed": [1], "ceiling": 128}),
            ("unknown", {}),
        ):
            with self.subTest(name=name, req=req):
                self.assertRaises(ValueError, solve, name, req)
                self.assertRaises(ValueError, reference, name, req)


def synthetic(count=10, delta="method"):
    profiles = {key: {pin("toggle"): pin("off"), pin("constant"): pin("fixed")}
                for key in design.PROFILES}
    shared = {key: pin(key) for key in design.PINS}
    pairs = []
    for i in range(count):
        base = dict(shared, **profiles, case=pin(["example", i]), group=pin(["group", i]))
        alt = dict(base)
        alt[delta] = ({**base[delta], pin("toggle"): pin("on")} if delta in design.PROFILES
                      else pin(["new", delta]))
        pairs.append([base, alt])
    return pairs


def prepare(pairs, stage="screen", excluded=None):
    previous = pin([a for a, _ in pairs]) if stage == "regression" else None
    return preregister(stage, pairs, excluded_groups=excluded or [], per_arm_ms=10, baseline_pin=previous)


def observation(pair, side, status="met", answer=0, elapsed=1):
    context = pair[side]
    valid = status in design.COMPLETE
    return dict(case=context["case"], side=["baseline", "candidate"][side],
                context=pin(context), status=status, evidence=pin([context, "receipt"]),
                value=pin(answer) if valid else None, controls_passed=(
                    True if valid else False if status == "control_failed" else None),
                elapsed_ms=elapsed)


class Design(unittest.TestCase):
    def test_screen_and_confirm_bounds(self):
        for count in (9, 10, 40, 41):
            for stage in ("screen", "confirm"):
                pairs = synthetic(count)
                if count in (10, 40):
                    self.assertEqual(json.loads(prepare(pairs, stage))["stage"], stage)
                else:
                    self.assertRaises(ValueError, prepare, pairs, stage)

    def test_single_factor_changes(self):
        for key in ("assumptions", "axioms", "scope", "method"):
            pairs = synthetic(delta=key)
            self.assertEqual(classify(*pairs[0]), key)
            plan = prepare(pairs)
            log = TrialLog(plan, pin(plan))
            for pair in pairs:
                log.record(**observation(pair, 0, "miss"))
                log.record(**observation(pair, 1))
            result = log.summary()
            self.assertEqual(result["wins"], 10 if key == "method" else None)
            self.assertIsNone(result["unadjusted_p"])
            if key != "method":
                self.assertRaises(ValueError, prepare, pairs, "confirm")
        a, b = synthetic(delta="axioms")[0]
        b["axioms"][pin("constant")] = pin("changed")
        self.assertRaises(ValueError, classify, a, b)

    def test_no_alias_or_unregistered_change(self):
        for key in sorted(design.PINS - {"method", "scope", "implementation"}):
            self.assertRaises(ValueError, prepare, synthetic(delta=key))
        a, b = synthetic()[0]
        self.assertRaises(ValueError, classify, a, a)
        self.assertRaises(ValueError, classify, a, dict(b, scope=pin("second delta")))
        self.assertRaises(ValueError, classify, a, dict(b, registry=None))
        self.assertRaises(ValueError, classify, a, dict(b, extra="unregistered"))
        pairs = synthetic()
        pairs[0][1]["method"] = pin("another method")
        self.assertRaises(ValueError, prepare, pairs)
        pairs = synthetic()
        pairs[-1] = pairs[0]
        self.assertRaises(ValueError, prepare, pairs)
        pairs = synthetic()
        self.assertRaises(ValueError, prepare, pairs, "confirm", [pairs[2][0]["group"]])
        plan = prepare(pairs)
        self.assertRaises(ValueError, TrialLog, plan, pin("wrong plan"))

    def test_frozen_contrast(self):
        pairs = synthetic(100, "implementation")
        pairs[0][1]["implementation"] = pin("different revision")
        self.assertRaises(ValueError, prepare, pairs, "regression")
        pairs = synthetic(delta="assumptions")
        pairs[1][1]["assumptions"][pin("toggle")] = pin("different switch")
        self.assertRaises(ValueError, prepare, pairs)
        pairs = synthetic()
        for ctx in pairs[0]:
            ctx["metric"] = pin("locally redefined metric")
        self.assertRaises(ValueError, prepare, pairs, "confirm")
        self.assertRaises(ValueError, prepare, pairs, "screen")

    def test_failed_control_and_negative_records(self):
        pairs = synthetic()
        plan = prepare(pairs, "confirm")
        log = TrialLog(plan, pin(plan))
        row = observation(pairs[0], 0, "miss")
        self.assertTrue(log.record(**row))
        self.assertFalse(log.record(**row))
        self.assertRaises(ValueError, log.record, **dict(row, status="met"))
        alt = observation(pairs[0], 1)
        for bad in (dict(alt, evidence=row["evidence"]), dict(alt, context=row["context"]),
                    dict(alt, controls_passed=False), dict(alt, value=None),
                    dict(alt, elapsed_ms=-1), dict(alt, elapsed_ms=False)):
            self.assertRaises(ValueError, log.record, **bad)
        log.record(**observation(pairs[0], 1, "control_failed"))
        for pair in pairs[1:]:
            for side in (0, 1):
                log.record(**observation(pair, side))
        summary = log.summary()
        self.assertEqual(summary["outcomes"]["miss"], 1)
        self.assertEqual(summary["outcomes"]["control_failed"], 1)
        self.assertEqual(summary["checked_pairs"], 9)
        self.assertIsNone(summary["unadjusted_p"])
        self.assertIsNone(summary["wins"])
        self.assertEqual(len(log.lines().splitlines()), 20)
        for row in map(json.loads, log.lines().splitlines()):
            self.assertFalse(row["admitted"])
            self.assertIsNone(row["q"])

    def test_paired_confirmation(self):
        pairs = synthetic()
        plan = prepare(pairs, "confirm")
        log = TrialLog(plan, pin(plan))
        for i, pair in enumerate(pairs):
            log.record(**observation(pair, 0, "miss" if i < 9 else "met"))
            self.assertIsNone(log.summary()["unadjusted_p"])
            log.record(**observation(pair, 1, "met" if i < 9 else "miss"))
        self.assertEqual(log.summary()["wins"], 9)
        self.assertEqual(log.summary()["losses"], 1)
        self.assertEqual(log.summary()["unadjusted_p"], "11/512")

    def test_all_operational_stops_remain_separate(self):
        pairs = synthetic()
        plan = prepare(pairs)
        log = TrialLog(plan, pin(plan))
        for pair, status in zip(pairs, sorted(design.STATUSES - design.COMPLETE)):
            log.record(**observation(pair, 0, status))
        summary = log.summary()
        self.assertEqual(set(summary["outcomes"]), design.STATUSES - design.COMPLETE)
        self.assertEqual(summary["checked_pairs"], 0)
        self.assertIsNone(summary["wins"])

    def test_regression_controls(self):
        self.assertRaises(ValueError, prepare, synthetic(99, "implementation"), "regression")
        self.assertRaises(ValueError, prepare, synthetic(101, "implementation"), "regression")
        self.assertRaises(ValueError, prepare, synthetic(100), "regression")
        pairs = synthetic(100, "implementation")
        self.assertRaises(ValueError, preregister, "regression", pairs, excluded_groups=[],
                          per_arm_ms=10, baseline_pin=pin("wrong baseline"))
        plan = prepare(pairs, "regression")
        for fault in ("none", "difference", "timeout", "over_budget", "missing"):
            log = TrialLog(plan, pin(plan))
            for i, pair in enumerate(pairs):
                log.record(**observation(pair, 0))
                if i == 0 and fault == "missing":
                    continue
                log.record(**observation(pair, 1,
                    status="timeout" if i == 0 and fault == "timeout" else "met",
                    answer=1 if i == 0 and fault == "difference" else 0,
                    elapsed=11 if i == 0 and fault == "over_budget" else 1))
            self.assertEqual(log.summary()["exact_regression_pass"], fault == "none")
            self.assertFalse(log.summary()["admitted"])

    def test_statistics_and_missing_comparisons(self):
        self.assertIsNone(paired_exact(0, 0))
        self.assertEqual(paired_exact(4, 4), Fraction(1))
        self.assertEqual(paired_exact(0, 5), Fraction(1, 16))
        self.assertRaises(ValueError, paired_exact, True, 2)
        self.assertEqual(holm_adjust([Fraction(1, 25), None, Fraction(1, 100)]),
                         [Fraction(2, 25), None, Fraction(3, 100)])
        self.assertEqual(holm_adjust([Fraction(1, 5), Fraction(1, 5)]), [Fraction(2, 5)] * 2)
        self.assertRaises(ValueError, holm_adjust, [0.03])


if __name__ == "__main__":
    unittest.main(verbosity=2)

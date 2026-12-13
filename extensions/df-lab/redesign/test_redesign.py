"""Adversarial gates and deterministic scheduler tests on synthetic arithmetic only."""
from dataclasses import replace
import json
from pathlib import Path
import unittest

from .graph import Barrier, Graph, Rejected, digest, packet
from .protocol import choose, disjoint, passes, plan, stress
from .simulation import fixture, simulate


class GraphTests(unittest.TestCase):
    def setUp(self):
        self.case = fixture(501, (1, 2, 1, 2, 2, 8))
        self.nodes = self.case.graph.nodes

    def reject(self, index, **changes):
        ns = list(self.nodes)
        ns[index] = replace(ns[index], **changes)
        self.assertRaises(Rejected, Graph, tuple(ns))

    def test_cycle_or_dangling_edge(self):
        self.reject(8, parents=(2, 8))
        self.reject(8, parents=(2, 20))

    def test_duplicate_or_missing_node(self):
        self.reject(3, code=2)
        self.reject(8, parents=(2, 3))
        self.reject(8, parents=(2, 2, 4))
        self.reject(9, parents=(2, 5, 6, 7))

    def test_invalid_type_or_literal(self):
        self.reject(3, argument=True)
        self.reject(3, argument="N2")
        self.reject(3, kind="other")
        self.reject(8, ticks=0)
        self.reject(8, parents=[2, 3, 4])

    def test_missing_gate(self):
        self.reject(3, parents=(0,))
        self.reject(1, kind="premise")
        self.assertRaises(Rejected, packet, self.nodes[8], {2: 4})

    def test_unverified_premise_and_failed_control(self):
        for inputs, state in [({"premise": None}, "missing_premise"),
                              ({"control": 48}, "failed_control"), ({"control": 49.0}, "failed_control")]:
            result = simulate(self.case, "fifo", **inputs)
            self.assertEqual((result["state"], result["events"], result["work_ticks"]), (state, [], 0))
            self.assertIsNone(result["result"])

    def test_policy_switch_preserves_checked_values(self):
        left, right = (simulate(self.case, p) for p in ("fifo", "tail"))
        self.assertNotEqual(left["events"], right["events"])
        self.assertNotEqual(left["schedule"], right["schedule"])
        for key in ("science", "checked", "result", "work_ticks"):
            self.assertEqual(left[key], right[key])

    def test_delay_changes_only_schedule(self):
        left, right = (simulate(replace(self.case, lane_delay=d), "tail") for d in (0, 3))
        self.assertNotEqual(left["events"], right["events"])
        self.assertEqual(left["checked"], right["checked"])
        self.assertEqual(left["science"], right["science"])

    def test_cap_includes_both_in_flight(self):
        result = simulate(self.case, "fifo", cap=6)
        self.assertEqual(result["state"], "incomplete_budget")
        self.assertEqual(result["peak_reserved"], 6)
        self.assertEqual(result["work_ticks"], 6)
        self.assertEqual(set(result["checked"]), {2, 3})
        self.assertIsNone(result["result"])
        self.assertIsNone(result["grade"])
        stop_at = next(i for i, event in enumerate(result["events"]) if event[1] == "incomplete_budget")
        self.assertTrue(all(e[1] == "checked" for e in result["events"][stop_at + 1:]))

    def test_cap_and_plan_boundaries(self):
        self.assertFalse(simulate(self.case, "tail", cap=0)["checked"])
        for invalid in (1.0, True, -1, 4097):
            self.assertRaises(Rejected, simulate, self.case, "tail", cap=invalid)
        self.assertRaises(Rejected, simulate, self.case, "learn-live")

    def test_reject_dissent_shared_error_and_abstention(self):
        for fault, reason in (("dissent", "dissent"), ("abstain", "abstain"), ("shared_error", "invalid")):
            outcome = simulate(self.case, "fifo", fault=(2, fault))
            self.assertEqual(outcome["blocked"], {2: reason})
            self.assertEqual(outcome["pending"], [8, 10])
            self.assertIn(9, outcome["checked"])
            self.assertIsNone(outcome["result"])
            self.assertEqual(outcome["state"], "held")

    def test_fixtures_disjoint(self):
        self.assertRaises(Rejected, disjoint, [self.case], [self.case])

    def test_stress(self):
        self.assertEqual(stress()["schedules"], 300)


class BarrierTests(unittest.TestCase):
    def setUp(self):
        self.a, self.b = object(), object()
        self.payload = ("square", (4,))
        self.wall = Barrier(self.payload, self.a, self.b)
        self.blind = bytes(range(16))

    def seal(self, seat, value=16):
        stamp = self.wall.commitment(self.wall.invitation(seat), value, self.blind)
        self.wall.commit(seat, stamp)
        return stamp

    def test_unknown_or_reused_seat(self):
        self.assertRaises(Rejected, Barrier, self.payload, self.a, self.a)
        self.assertRaises(Rejected, self.wall.invitation, object())

    def test_packet_contents_and_no_prior_result(self):
        second = self.wall.invitation(self.b)
        self.seal(self.a)
        self.assertEqual(second, self.wall.invitation(self.b))
        self.assertEqual(second[1], self.payload)
        self.assertNotEqual(second[0], self.wall.invitation(self.a)[0])
        for bad in ((self.payload + ("identity",)), ("square", (True,)), ("add", (1, "earlier result"))):
            self.assertRaises(Rejected, Barrier, bad, self.a, self.b)

    def test_reject_early_reveal_and_unsettled_read(self):
        self.seal(self.a)
        self.assertRaises(Rejected, self.wall.reveal, self.a, 16, self.blind)
        self.seal(self.b)
        self.wall.reveal(self.a, 16, self.blind)
        self.assertRaises(Rejected, self.wall.decide)

    def test_collision_and_duplicate(self):
        left = self.seal(self.a)
        self.assertEqual(left, self.seal(self.a))
        self.assertRaises(Rejected, self.seal, self.a, 17)
        self.seal(self.b)
        self.assertRaises(Rejected, self.wall.reveal, self.a, 17, self.blind)
        for seat in (self.a, self.b, self.b):
            self.wall.reveal(seat, 16, self.blind)
        self.assertEqual(self.wall.decide(), ("checked", 16))

    def test_replay_between_seats(self):
        stamp = self.seal(self.a)
        self.wall.commit(self.b, stamp)
        self.assertRaises(Rejected, self.wall.reveal, self.b, 16, self.blind)

    def test_withdrawal(self):
        self.seal(self.a)
        self.seal(self.b)
        self.wall.withdraw()
        self.assertRaises(Rejected, self.wall.reveal, self.b, 16, self.blind)
        self.assertRaises(Rejected, self.wall.decide)


class ProtocolTests(unittest.TestCase):
    def test_registration(self):
        expected = json.loads(Path(__file__).with_name("registration.json").read_bytes())
        self.assertEqual(plan(), expected)

    def test_evidence_binding_and_totals(self):
        report = json.loads(Path(__file__).with_name("evidence.json").read_bytes())
        frozen = plan()
        self.assertEqual(report["plan"], frozen)
        dev = report["development"]
        self.assertEqual(report["selected"], choose(dev))
        self.assertEqual(report["selection_pin"], digest([frozen["id"], dev, report["selected"]]))
        confirm = report["confirmation"]
        self.assertEqual(confirm["policy"], report["selected"])
        self.assertEqual(report["meets_toy_criterion"], passes(confirm))
        for record in [*dev, confirm]:
            trials = record["trials"]
            self.assertEqual(sum(t["elapsed"][0] - t["elapsed"][1] for t in trials),
                             record["ticks_saved"])
            self.assertTrue(all(t["equal"] and t["work"][0] == t["work"][1] for t in trials))
        self.assertEqual(report["admissions"], 0)
        self.assertFalse(report["policy_changed"])

    def test_selection_rules(self):
        choices = [{"policy": p, "valid": True, "ticks_saved": 0} for p in ("short", "tail")]
        self.assertIsNone(choose(choices))
        self.assertRaises(Rejected, choose, choices[::-1])
        choices[0]["ticks_saved"] = choices[1]["ticks_saved"] = 2
        self.assertEqual(choose(choices), "short")
        choices[0]["valid"] = False
        self.assertIsNone(choose(choices))

    def test_average_gain_cannot_hide_regression(self):
        self.assertFalse(passes({"valid": True, "ticks_saved": 4,
                                 "trials": [{"elapsed": [9, 4]}, {"elapsed": [1, 2]}]}))

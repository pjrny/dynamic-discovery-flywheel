"""Disposable fault checks for automatic handoff, cancellation and retained evidence."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Scheduler, Hold, make_plan


class InterruptedWrite(RuntimeError):
    """Simulate loss of the local writer before its transaction commits."""


class RelayFaults(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "fault.sqlite"
        self.plan = make_plan()

    def open(self, resource="standard", expected=None):
        writer = Scheduler(self.path, self.plan, "cooperative", resource,
                           clock=lambda: 1000000, expected=expected)
        self.addCleanup(writer.db.close)
        return writer

    def blocked(self, fn, *args):
        with self.assertRaises(Hold):
            fn(*args)

    def start(self, db, role="first", group=0):
        return db.execute(db.reserve(group, role))

    def linked(self, db):
        raw = self.start(db)
        reply = db.accept(raw, 8, 4)
        self.assertIs(reply["applied"], True)
        self.assertEqual(db.progress(0, "second")["dependency"], reply["receipt"])
        return raw

    def lane(self, report, role):
        rows = [r for r in report["lanes"] if r["group"] == 0 and r["role"] == role]
        self.assertEqual(len(rows), 1)
        return rows[0]

    def test_failure_between_return_and_hint_rolls_back_both(self):
        db = self.open()
        raw = self.start(db)
        before = [db.progress(0, who) for who in ("first", "second")]
        append = db.append
        events = []

        def interrupted(kind, data):
            if kind == "hint":
                self.assertEqual(events, ["return"])
                raise InterruptedWrite("injected before hint append")
            head = append(kind, data)
            events.append(kind)
            return head

        with patch.object(db, "append", side_effect=interrupted):
            with self.assertRaises(InterruptedWrite):
                db.accept(raw, 8, 4)
        self.assertEqual(events, ["return"])
        peer = self.open(expected=before[0]["head"])
        for writer in (db, peer):
            self.assertEqual([writer.progress(0, who) for who in ("first", "second")], before)
        # Retry the same delivery, never dispatch a second time.
        accepted = peer.accept(raw, 8, 4)
        self.assertIs(accepted["applied"], True)
        self.assertIs(accepted["duplicate"], False)
        self.assertEqual(db.progress(0, "second")["dependency"], accepted["receipt"])
        report = db.report(peer.close())
        self.assertEqual(report["dispatches"], 1)
        self.assertEqual(report["charged_ms"], 8)
        self.assertEqual(report["charged_cpu"], 4)
        self.assertEqual(self.lane(report, "first")["receipts"], [accepted["receipt"]])

    def completed_then_revoked(self, conflict):
        db = self.open()
        raw = self.linked(db)
        receipts = []
        for lo in range(0, 16, 4):
            card = db.reserve(0, "second")
            self.assertEqual(card["bounds"], [lo, lo + 4])
            receipts.append(db.settle(db.execute(card), 14, 8))
        self.assertEqual(db.progress(0, "second")["remaining"], 0)
        if conflict:
            self.blocked(db.accept, raw, 9, 4)
        else:
            db.withdraw(0, "first")
        peer = self.open()
        self.assertTrue(peer.progress(0, "second")["stop"])
        report = peer.report(peer.close())
        lane = self.lane(report, "second")
        self.assertEqual(lane["coverage"], 16)
        self.assertEqual(lane["receipts"], receipts)
        self.assertTrue(lane["stop"])
        self.assertFalse(lane["complete"])
        self.assertIsNone(lane["output"])
        self.assertEqual(report["charged_ms"], 64)
        self.assertEqual(set(report["conflicts"]), {raw["grant"]} if conflict else set())
        self.assertEqual(report["admissions"], 0)
        self.assertIsNone(report["scientific_q"])

    def test_withdrawal_revokes_already_complete_dependent(self):
        self.completed_then_revoked(False)

    def test_conflict_revokes_already_complete_dependent(self):
        self.completed_then_revoked(True)

    def test_conflict_repeat_no_recharge_or_second_quarantine(self):
        db = self.open()
        raw = self.linked(db)
        self.start(db, "second")
        self.blocked(db.accept, raw, 9, 4)
        stopped = db.progress(0, "second")
        self.assertTrue(stopped["stop"])
        self.assertFalse(stopped["pending"])
        peer = self.open(expected=stopped["head"])
        self.blocked(peer.settle, raw, 9, 4)
        self.blocked(db.accept, raw, 9, 4)
        self.assertEqual(stopped, peer.progress(0, "second"))
        report = peer.report(db.close())
        self.assertEqual(set(report["conflicts"]), {raw["grant"]})
        self.assertEqual(report["charged_ms"], 8 + self.plan["limits"]["lease_wall"])
        self.assertEqual(report["charged_cpu"], 4 + self.plan["limits"]["lease_cpu"])
        self.assertEqual(report["dispatches"], 2)

    def interrupted_donor(self, unknown):
        db = self.open()
        self.linked(db)
        recipient = self.start(db, "second")
        donor = self.start(db)
        if unknown:
            state = db.progress(0, "first")
            db.reconcile_unknown(0, "first", expected_head=state["head"],
                                 fence=state["fence"], worker_terminal=True)
        else:
            partial = dict(donor, state="timeout", values=donor["values"][:1])
            self.assertIs(db.accept(partial, 8, 4)["applied"], False)
            self.assertTrue(db.progress(0, "first")["recovery"])
        peer = self.open()
        self.assertTrue(peer.progress(0, "second")["stop"])
        self.assertFalse(peer.progress(0, "second")["pending"])
        self.blocked(peer.accept, recipient, 14, 8)
        self.blocked(peer.reserve, 0, "second")
        report = peer.report(peer.close())
        self.assertEqual(self.lane(report, "first")["coverage"], 2 if unknown else 3)
        self.assertEqual(self.lane(report, "second")["coverage"], 0)
        lease = self.plan["limits"]["lease_wall"]
        self.assertEqual(report["charged_ms"], 8 + lease + (lease if unknown else 8))
        self.assertFalse(report["conflicts"])

    def test_timeout_after_link_cancels_inflight_recipient(self):
        self.interrupted_donor(False)

    def test_unknown_after_link_cancels_inflight_recipient(self):
        self.interrupted_donor(True)

    def test_conflict_after_seal_never_reopens_or_mutates(self):
        db = self.open()
        raw = self.linked(db)
        seal = db.close()
        before = db.report(seal)
        peer = self.open(expected=seal)
        self.blocked(peer.accept, raw, 9, 4)
        self.blocked(db.settle, raw, 8, 5)
        self.assertEqual(peer.close(), seal)
        self.assertEqual(db.report(seal), before)
        self.assertFalse(before["conflicts"])
        self.assertEqual(before["charged_ms"], 8)

    def test_cap_with_two_dispatches_retains_both_checked_prefixes(self):
        db = self.open("cap")
        self.linked(db)
        first = self.start(db)
        second = self.start(db, "second")
        # 8 spent + two live 200 ms leases + next lease exceeds the 600 ms cap.
        self.assertFalse(db.check_capacity(0))
        head = db.progress(0, "second")["head"]
        peer = self.open("cap", expected=head)
        self.blocked(peer.close)
        self.assertIs(peer.accept(second, 14, 8)["applied"], False)
        self.assertIs(db.accept(first, 8, 4)["applied"], False)
        for who in ("first", "second"):
            self.assertEqual(peer.progress(0, who)["stop"], "capacity")
            self.blocked(peer.reserve, 0, who)
        peer.settle(self.start(peer, group=1), 8, 4)
        report = db.report(peer.close())
        self.assertEqual(len(report["capacity_stops"]), 1)
        stop = report["capacity_stops"][0]
        self.assertEqual((stop["charged"], stop["reserved"], stop["in_flight"]), (8, 400, 2))
        self.assertEqual(report["charged_ms"], 38)
        for who in ("first", "second"):
            lane = self.lane(report, who)
            self.assertEqual(lane["coverage"], 4)
            self.assertFalse(lane["complete"])
            self.assertIsNone(lane["output"])
        self.assertIsNone(report["scientific_q"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

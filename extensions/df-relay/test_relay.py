"""Adversarial checks for the cooperative relay, using disposable generated controls."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
from threading import Barrier
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Hold, Scheduler, audit_result, make_plan, pin


class Clock:
    def __init__(self):
        self.now = 1_000_000

    def __call__(self):
        return self.now


class RelayChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "relay.sqlite"
        self.plan = make_plan()
        self.clock = Clock()
        self.db = self.connect()

    def connect(self, *, expected=None, mode="cooperative", path=None):
        db = Scheduler(path or self.path, self.plan, mode, clock=self.clock, expected=expected)
        self.addCleanup(db.db.close)
        return db

    def dispatch(self, i=0, role="first"):
        return self.db.execute(self.db.reserve(i, role))

    def manual(self, i=0, role="first", ms=8):
        return self.db.settle(self.dispatch(i, role), ms, 4)

    def blocked(self, fn, *args):
        with self.assertRaises(Hold):
            fn(*args)

    def outcome(self, response, applied):
        self.assertEqual(set(response), {"receipt", "applied", "duplicate"})
        self.assertIs(response["duplicate"], False)
        self.assertIs(response["applied"], applied)
        self.assertRegex(response["receipt"], r"^[a-f0-9]{64}$")
        return response["receipt"]

    def untouched(self, db, i=0, role="second"):
        row = db.progress(i, role)
        self.assertIsNone(row["dependency"])
        self.assertEqual(row["scheduled_width"], 2)

    def test_auto_link_before_loop_end_and_no_reverse(self):
        db = self.db
        first = self.outcome(db.accept(self.dispatch(), 10, 4), True)
        self.assertEqual(db.progress(0, "first")["remaining"], 14)
        self.assertEqual(db.progress(0, "second")["dependency"], first)
        self.blocked(db.report, first)
        self.untouched(db, 1)
        card = db.reserve(0, "second")
        self.assertEqual(card["bounds"], [0, 4])
        self.assertEqual(set(card), {"grant", "bounds", "inputs", "controls"})
        linked = self.outcome(db.accept(db.execute(card), 14, 8), False)
        self.blocked(db.issue_hint, linked, 0, "first")
        self.untouched(db, role="first")
        self.outcome(db.accept(self.dispatch(), 8, 4), False)
        self.assertEqual(db.progress(0, "second")["dependency"], first)
        report = db.report(db.close())
        self.assertEqual(report["charged_ms"], 32)
        self.assertEqual(report["unique_links"], 1)
        self.assertEqual(report["linked_attempts"], 1)
        self.assertEqual(report["admissions"], 0)
        self.assertIsNone(report["scientific_q"])

    def test_reverse_even_if_unlinked_and_fast(self):
        db = self.db
        h = self.outcome(db.accept(self.dispatch(role="second"), 8, 4), False)
        self.blocked(db.issue_hint, h, 0, "first")
        self.untouched(db, role="first")
        h = self.outcome(db.accept(self.dispatch(), 8, 4), False)
        self.blocked(db.issue_hint, h, 0, "second")
        self.untouched(db)

    def test_threshold_exceeded_no_link(self):
        db = self.db
        h = self.outcome(db.accept(self.dispatch(), 11, 4), False)
        self.assertEqual(db.progress(0, "first")["processed"], 2)
        self.blocked(db.issue_hint, h, 0, "second")
        self.untouched(db)

    def test_unstarted_or_unbound_delivery(self):
        db = self.db
        card = db.reserve(0, "first")
        before = db.progress(0, "first")
        self.blocked(db.issue_hint, card["grant"], 0, "second")
        self.blocked(db.accept, audit_result(card), 8, 4)
        self.assertEqual(db.progress(0, "first"), before)
        raw = db.execute(card)
        before = db.progress(0, "first")
        self.blocked(db.execute, card)
        for changes in ({"grant": pin("unknown")}, {"card_pin": pin("foreign")},
                        {"values": raw["values"][:1]}, {"score": 1}):
            self.blocked(db.accept, dict(raw, **changes), 8, 4)
            self.assertEqual(before, db.progress(0, "first"))
        self.blocked(db.accept, raw, 7, 4)
        self.assertEqual(before, db.progress(0, "first"))
        self.outcome(db.accept(raw, 8, 4), True)

    def test_control_failure_and_disagreement(self):
        for kind in ("control_failed", "disagreement"):
            with self.subTest(kind=kind):
                db = self.connect(path=self.path.with_name(kind + ".sqlite"))
                raw = db.execute(db.reserve(0, "first"))
                if kind == "control_failed":
                    raw["controls"] = []
                else:
                    raw["values"][1] = [[-1, 10]]
                h = self.outcome(db.accept(raw, 8, 4), False)
                self.blocked(db.issue_hint, h, 0, "second")
                self.untouched(db)
                self.assertEqual(db.progress(0, "first")["processed"], 0)
                self.assertTrue(db.progress(0, "first")["frozen"])
                report = db.report(db.close())
                self.assertEqual(report["counts"][kind], 1)
                self.assertNotIn(h, report["anchors"])

    def test_manual_dedup_cross_writer_and_replay(self):
        db = self.db
        raw = self.dispatch()
        h = db.settle(raw, 8, 4)
        self.untouched(db)
        hint = db.issue_hint(h, 0, "second")
        peer = self.connect(expected=db.progress(0, "first")["head"])
        db.use_hint(hint)
        after = db.progress(0, "second")
        self.assertEqual(peer.settle(raw, 8, 4), h)
        self.blocked(peer.use_hint, hint)
        self.blocked(peer.issue_hint, h, 0, "second")
        self.assertEqual(after, peer.progress(0, "second"))
        self.assertEqual(peer.report(db.close())["charged_ms"], 8)

    def test_scope_context_and_content_attacks(self):
        db = self.db
        h = self.manual()
        before = db.progress(0, "second")
        for args in ((h, 1, "second"), (h, 0, "first"), (h, False, "second"),
                     (h, 0, "solo"), (pin("foreign"), 0, "second")):
            self.blocked(db.issue_hint, *args)
        hint = db.issue_hint(h, 0, "second")
        for change in ({"context": pin("different")}, {"width": 2}, {"width": True},
                       {"i": 1}, {"i": False}, {"role": "first"}, {"source": pin("other")},
                       {"challenge": pin("other")}, {"profile": pin("other")},
                       {"method": "other"}, {"controls": []}, {"axiom": 1}, {"score": 1}):
            with self.subTest(change=change):
                self.blocked(db.use_hint, dict(hint, **change))
                self.assertEqual(before, db.progress(0, "second"))
        db.use_hint(hint)
        self.assertEqual(db.progress(0, "second")["dependency"], h)

    def test_foreign_journal_receipt_and_challenge(self):
        db = self.db
        h = self.manual()
        hint = db.issue_hint(h, 0, "second")
        other = self.connect(path=self.path.with_name("other.sqlite"))
        raw = other.execute(other.reserve(0, "first"))
        h2 = other.settle(raw, 8, 4)
        self.assertNotEqual(h, h2)
        self.blocked(other.issue_hint, h, 0, "second")
        self.blocked(other.use_hint, hint)
        self.blocked(other.use_hint, dict(hint, source=h2))
        self.untouched(other)

    def test_stale_on_donor_reservation_and_advance(self):
        db = self.db
        h = self.manual()
        hint = db.issue_hint(h, 0, "second")
        card = db.reserve(0, "first")
        self.blocked(db.issue_hint, h, 0, "second")
        self.blocked(db.use_hint, hint)
        h2 = db.settle(db.execute(card), 8, 4)
        self.blocked(db.issue_hint, h, 0, "second")
        self.blocked(db.issue_hint, h2, 0, "second")
        self.blocked(db.use_hint, hint)
        self.untouched(db)

    def test_subsequent_timeout_invalidates_earlier_hint(self):
        db = self.db
        h = self.manual()
        hint = db.issue_hint(h, 0, "second")
        raw = dict(self.dispatch(), state="timeout", values=[], controls=[])
        self.outcome(db.accept(raw, 8, 4), False)
        self.clock.now += self.plan["limits"]["cooldown_ms"]
        peer = self.connect()
        self.assertTrue(peer.progress(0, "first")["recovery"])
        self.assertEqual(peer.progress(0, "first")["processed"], 2)
        self.blocked(peer.issue_hint, h, 0, "second")
        self.blocked(peer.use_hint, hint)
        self.untouched(peer)

    def test_retry_and_partial_are_not_clean_first_attempts(self):
        db = self.db
        for i, state in enumerate(("timeout", "model_throttle", "ssd_throttle")):
            with self.subTest(state=state):
                raw = self.dispatch(i)
                n = 1 if i == 0 else 0
                raw.update(state=state, values=raw["values"][:n])
                if not n:
                    raw["controls"] = []
                h = self.outcome(db.accept(raw, 8, 4), False)
                self.blocked(db.issue_hint, h, i, "second")
                self.assertEqual(db.progress(i, "first")["processed"], n)
                self.blocked(db.reserve, i, "first")
                self.clock.now += self.plan["limits"]["cooldown_ms"]
                card = db.reserve(i, "first")
                self.assertEqual(card["bounds"], [n, n + 2])
                retry = self.outcome(db.accept(db.execute(card), 8, 4), False)
                self.blocked(db.issue_hint, retry, i, "second")
                self.untouched(db, i)

    def test_active_receiver_blocks_manual_and_automatic(self):
        db = self.db
        h = self.manual()
        hint = db.issue_hint(h, 0, "second")
        db.reserve(0, "second")
        self.blocked(db.issue_hint, h, 0, "second")
        self.blocked(db.use_hint, hint)
        db.reserve(1, "second")
        self.outcome(db.accept(self.dispatch(1), 8, 4), False)
        self.assertEqual(db.progress(1, "first")["processed"], 2)
        self.assertTrue(db.progress(1, "second")["pending"])
        self.untouched(db, 1)

    def test_withdrawn_before_use_and_late_reply(self):
        db = self.db
        for i, role in enumerate(("first", "second")):
            h = self.manual(i)
            hint = db.issue_hint(h, i, "second")
            db.withdraw(i, role)
            self.blocked(db.issue_hint, h, i, "second")
            self.blocked(db.use_hint, hint)
            self.untouched(db, i)
        raw = self.dispatch(2)
        db.withdraw(2, "first")
        self.blocked(db.accept, raw, 8, 4)
        self.untouched(db, 2)

    def test_withdrawn_after_use_stops_dependent(self):
        db = self.db
        self.outcome(db.accept(self.dispatch(), 8, 4), True)
        linked = self.dispatch(role="second")
        db.withdraw(0, "first")
        self.blocked(db.accept, linked, 14, 8)
        self.assertTrue(db.progress(0, "second")["stop"])
        self.blocked(db.reserve, 0, "second")
        self.outcome(db.accept(self.dispatch(1), 8, 4), True)

    def test_closed_and_sealed(self):
        db = self.db
        h = self.manual()
        hint = db.issue_hint(h, 0, "second")
        seal = db.close()
        self.blocked(db.issue_hint, h, 0, "second")
        self.blocked(db.use_hint, hint)
        self.assertEqual(db.close(), seal)
        solo = self.connect(mode="sealed", path=self.path.with_name("solo.sqlite"))
        raw = solo.execute(solo.reserve(0, "solo"))
        only = self.outcome(solo.accept(raw, 8, 4), False)
        self.blocked(solo.issue_hint, only, 0, "solo")
        self.blocked(solo.use_hint, hint)
        self.blocked(solo.report, only)
        self.untouched(solo, role="solo")
        self.assertEqual(solo.report(solo.close())["unique_links"], 0)

    def test_conflicting_cost_quarantine_survives_rollback_and_reopen(self):
        db = self.db
        raw = self.dispatch()
        h = db.settle(raw, 8, 4)
        stale = db.issue_hint(h, 0, "second")
        previous = db.progress(0, "first")["head"]
        self.blocked(db.settle, raw, 9, 4)
        current = db.progress(0, "first")["head"]
        self.assertNotEqual(previous, current)
        peer = self.connect(expected=current)
        self.assertTrue(peer.progress(0, "first")["stop"])
        self.blocked(peer.issue_hint, h, 0, "second")
        self.blocked(peer.use_hint, stale)
        self.blocked(peer.reserve, 0, "first")
        self.untouched(peer)
        self.outcome(peer.accept(self.dispatch(1), 8, 4), True)

    def test_conflicting_payload_quarantines_active_dependent_only(self):
        db = self.db
        raw = self.dispatch()
        h = self.outcome(db.accept(raw, 8, 4), True)
        dependent = self.dispatch(role="second")
        other = self.dispatch(1)
        conflict = deepcopy(raw)
        conflict["values"][0] = [[-1, 10]]
        self.blocked(db.accept, conflict, 8, 4)
        peer = self.connect()
        for role in ("first", "second"):
            self.assertTrue(peer.progress(0, role)["stop"])
            self.blocked(peer.reserve, 0, role)
        self.blocked(peer.issue_hint, h, 0, "second")
        self.blocked(peer.settle, dependent, 14, 8)
        self.assertEqual(peer.progress(0, "first")["processed"], 2)
        self.assertEqual(peer.progress(0, "second")["processed"], 0)
        self.assertTrue(peer.progress(1, "first")["pending"])
        self.outcome(peer.accept(other, 8, 4), True)
        report = peer.report(peer.close())
        self.assertIsNone(report["scientific_q"])
        self.assertEqual(report["admissions"], 0)
        self.assertEqual(report["charged_ms"], 216)

    def test_two_simultaneous_accepts_once(self):
        db = self.db
        raw = self.dispatch()
        ready = Barrier(2, timeout=15)

        def deliver():
            # Separate connections, one shared journal, no sleeps or ordering assumption.
            with Scheduler(self.path, self.plan, "cooperative", clock=self.clock) as writer:
                ready.wait()
                return writer.accept(deepcopy(raw), 8, 4)

        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(deliver) for _ in range(2)]
            responses = [job.result(timeout=30) for job in jobs]
        initial, retry = sorted(responses, key=lambda r: r["duplicate"])
        h = self.outcome(initial, True)
        self.assertIs(retry["duplicate"], True)
        self.assertEqual(retry["receipt"], h)
        state = db.progress(0, "second")
        self.assertEqual(state["dependency"], h)
        self.assertEqual(state["scheduled_width"], 4)
        self.assertEqual(db.settle(raw, 8, 4), h)
        self.assertEqual(state, db.progress(0, "second"))
        report = db.report(db.close())
        self.assertEqual(report["charged_ms"], 8)
        self.assertEqual(report["dispatches"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Regression checks for replay anchors, sealed screening and invalid retries."""
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Hold, Scheduler, make_plan, pin


class AnchorChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "disposable.sqlite"
        self.plan = make_plan()

    def writer(self, mode="cooperative", expected=None):
        db = Scheduler(self.path, self.plan, mode, expected=expected)
        self.addCleanup(db.db.close)
        return db

    def snapshot(self, writer):
        # Only the temporary fixture is copied. Both snapshots live in memory.
        copy = sqlite3.connect(":memory:")
        self.addCleanup(copy.close)
        writer.db.backup(copy)
        return copy

    def test_restored_prefix_cannot_discard_withdrawal(self):
        db = self.writer()
        h = db.settle(db.execute(db.reserve(0, "first")), 8, 4)
        notice = [{"kind": "checked", "receipt": h}]
        self.assertEqual(db.screen(notice)["decisions"], ["eligible"])
        hint = db.issue_hint(h, 0, "second")
        past = self.snapshot(db)
        db.withdraw(0, "first")
        checkpoint = db.progress(0, "first")["head"]
        current = self.snapshot(db)

        # Simulate a valid, internally consistent but older storage image.
        past.backup(db.db)
        with self.assertRaises(Hold):
            db.screen(notice)
        # A failed transaction must not erase the last committed anchor.
        with self.assertRaises(Hold):
            db.progress(0, "second")
        with self.assertRaises(Hold):
            db.screen(notice)
        with self.assertRaises(Hold):
            db.use_hint(hint)
        with self.assertRaises(Hold):
            self.writer(expected=checkpoint)

        current.backup(db.db)
        for writer in (db, self.writer(expected=checkpoint)):
            self.assertEqual(writer.screen(notice),
                             {"head": checkpoint, "decisions": ["ineligible"]})
            self.assertEqual(writer.progress(0, "first")["stop"], "withdrawn")
            self.assertIsNone(writer.progress(0, "second")["dependency"])

    def test_failed_request_before_rollback_does_not_forget_anchor(self):
        db = self.writer()
        h = db.settle(db.execute(db.reserve(0, "first")), 8, 4)
        past = self.snapshot(db)
        db.withdraw(0, "first")
        with self.assertRaises(Hold):
            db.issue_hint(h, 0, "second")
        past.backup(db.db)
        with self.assertRaises(Hold):
            db.issue_hint(h, 0, "second")
        with self.assertRaises(Hold):
            db.screen([{"kind": "checked", "receipt": h}])

    def test_sealed_checked_notices_do_not_disclose_membership(self):
        db = self.writer(mode="sealed")
        h = db.settle(db.execute(db.reserve(0, "solo")), 8, 4)
        notices = [{"kind": "checked", "receipt": value}
                   for value in (pin("foreign"), h, pin("other"), h)]
        for closed in (False, True):
            with self.subTest(closed=closed):
                if closed:
                    db.close()
                before = db.progress(0, "solo")
                self.assertEqual(db.screen(notices),
                                 {"head": before["head"], "decisions": ["ineligible"] * 4})
                self.assertEqual(db.progress(0, "solo"), before)

    def test_malformed_retries_never_create_quarantine(self):
        db = self.writer()
        raw = db.execute(db.reserve(0, "first"))
        accepted = db.accept(raw, 8, 4)
        self.assertIs(accepted["applied"], True)
        before = [db.progress(0, role) for role in ("first", "second")]
        bad = [({"grant": raw["grant"]}, 8, 4),
               (dict(raw, card_pin=pin("wrong card")), 8, 4),
               (raw, -1, 4), (raw, 8, -1)]
        for receive in (db.accept, db.settle):
            for i, args in enumerate(bad):
                with self.subTest(api=receive.__name__, mutation=i):
                    with self.assertRaises(Hold):
                        receive(*args)
                    self.assertEqual([db.progress(0, role) for role in ("first", "second")],
                                     before)
        peer = self.writer(expected=before[0]["head"])
        self.assertEqual(peer.settle(raw, 8, 4), accepted["receipt"])
        report = peer.report(db.close())
        self.assertFalse(report["conflicts"])
        self.assertEqual(report["dispatches"], 1)
        self.assertEqual((report["charged_ms"], report["charged_cpu"]), (8, 4))


if __name__ == "__main__":
    unittest.main(verbosity=2)

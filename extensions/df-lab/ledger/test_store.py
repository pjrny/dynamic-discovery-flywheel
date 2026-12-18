"""Synthetic lifecycle and race checks only. No solver, model, network or durable fixture."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest
from unittest.mock import patch

from .store import Ledger, LedgerError, pin, ROOT

LIMITS = dict(wall_cap_ms=1000, cpu_cap_ms=1500)
A = dict(case=pin("case"), stage="solver", context=pin("scope"), mode="sealed",
         request=pin("first"), wall_ms=500, cpu_ms=750)
B = dict(A,request=pin("second"),arm=pin("arm B"))
OK = dict(status="checked",result=pin("return"),evidence=pin("evidence"),
          wall_ms=120,cpu_ms=180,controls_passed=True)


class LocalLedger(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/"sandbox.sqlite"

    def db(self,**kwargs):
        return Ledger(self.path,**dict(LIMITS,**kwargs))

    def test_reopen_and_replay(self):
        with self.db() as db:
            first=db.reserve(**A)
            head=db.verify()
            self.assertEqual(head,first)
        with self.db() as db:
            self.assertEqual(db.lookup(A["request"]),dict(token=first,receipt=None,status="reserved"))
            self.assertRaises(LedgerError,db.reserve,**A)
            receipt=db.finish(first,**OK)
            self.assertEqual(db.verify(),receipt)
        with self.db() as db:
            self.assertEqual(db.finish(first,**OK),receipt)
            self.assertEqual(db.summary()["events"],3)
            self.assertEqual(db.summary()["charged_wall_ms"],120)
            self.assertEqual(db.summary()["observed_solver_hours"],120/3600000)

    def test_strict_inputs(self):
        with self.db() as db:
            for change in (dict(wall_ms=True),dict(cpu_ms=1.0),dict(mode="open"),dict(case="plain"),
                           dict(stage="../a"),dict(context=0),dict(arm=""),dict(spend_usd=1),
                           dict(spend_usd=False),dict(request="0"*64)):
                self.assertRaises(LedgerError,db.reserve,**dict(A,**change))
            first=db.reserve(**A)
            for change in (dict(spend_usd=1), dict(status="found"), dict(controls_passed=1),
                           dict(wall_ms=0),dict(result=None),dict(evidence=1),dict(status="timeout"),
                           dict(cpu_ms=-1),dict(status="control_failed",result=None)):
                self.assertRaises(LedgerError,db.finish,first,**dict(OK,**change))
            self.assertEqual(db.summary()["window_in_flight"],1)

    def test_return_conflict_and_evidence_reuse(self):
        with self.db() as db:
            first=db.reserve(**A)
            next_token=db.reserve(**B)
            db.finish(first,**OK)
            self.assertRaises(LedgerError,db.finish,first,**dict(OK,result=pin("different")))
            self.assertRaises(LedgerError,db.finish,next_token,**OK)
            self.assertRaises(LedgerError,db.reserve,**dict(A,request=pin("changed")))
            self.assertEqual(db.summary()["window_in_flight"],1)

    def test_withdrawal(self):
        with self.db() as db:
            claim=db.reserve(**A)
            cancel=db.withdraw(claim)
            self.assertEqual(db.withdraw(claim),cancel)
            self.assertRaises(LedgerError,db.finish,claim,**OK)
            self.assertRaises(LedgerError,db.reserve,**dict(A,request=pin("retry")))
            self.assertEqual(db.summary()["charged_wall_ms"],500)
            self.assertEqual(db.summary()["observed_wall_ms"],0)
            self.assertEqual(db.lookup(A["request"])["status"],"withdrawn")

    def test_unknown_interruption(self):
        with self.db() as db:
            claim=db.reserve(**A)
        with self.db() as db:
            self.assertRaises(LedgerError,db.close_window)
            db.interrupt(claim)
            self.assertEqual(db.summary()["charged_cpu_ms"],750)
            self.assertRaises(LedgerError,db.reserve,**dict(A,request=pin("retry")))
            self.assertEqual(db.summary()["window_status_counts"]["interrupted"],1)

    def test_caps_sum_in_flight_and_observed(self):
        with self.db() as db:
            first=db.reserve(**A)
            for change in (dict(wall_ms=501),dict(cpu_ms=751)):
                self.assertRaises(LedgerError,db.reserve,**dict(B,**change))
            second=db.reserve(**B)
            self.assertEqual(db.summary()["remaining_cpu_ms"],0)
            db.finish(first,**OK)
            self.assertEqual(db.summary()["remaining_wall_ms"],380)
            db.withdraw(second)
            self.assertEqual(db.summary()["charged_wall_ms"],620)
            self.assertEqual(db.summary()["charged_cpu_ms"],930)
            self.assertEqual(db.summary()["reserved_wall_ms"],0)

    def test_per_case_cap_crosses_modes_and_contexts(self):
        with self.db(case_wall_cap_ms=800,case_cpu_cap_ms=1100) as db:
            db.reserve(**A)
            change=dict(B,mode="cooperative",stage="judge",context=pin("other context"))
            self.assertRaises(LedgerError,db.reserve,**change)
            self.assertEqual(db.summary(case=A["case"])["remaining_wall_ms"],300)
            self.assertEqual(db.summary(case=A["case"])["remaining_cpu_ms"],350)
            db.reserve(**dict(change,case=pin("other")))
            self.assertEqual(db.summary()["remaining_wall_ms"],0)

    def test_throttle_cooldown_and_ceiling(self):
        with patch("ledger.store._now",return_value=1000) as clock:
            with self.db() as db:
                claim=db.reserve(**A)
                db.finish(claim,status="timeout",evidence=pin(1),wall_ms=50,cpu_ms=10)
                self.assertRaises(LedgerError,db.reserve,**dict(A,request=pin(2)))
            clock.return_value=6000
            with self.db() as db:
                self.assertRaises(LedgerError,db.reserve,**dict(A,request=pin(2),cpu_ms=740))
                for i,status in enumerate(("model_throttle","ssd_throttle"),2):
                    claim=db.reserve(**dict(A,request=pin(i)))
                    db.finish(claim,status=status,evidence=pin(i),wall_ms=10,cpu_ms=0)
                    clock.return_value+=5000
                self.assertRaises(LedgerError,db.reserve,**dict(A,request=pin(4)))
                summary=db.summary()
                self.assertEqual(summary["charged_wall_ms"],70)
                for status in ("model_throttle","ssd_throttle","timeout"):
                    self.assertEqual(summary["window_status_counts"][status],1)
                self.assertNotIn("control_failed",summary["window_status_counts"])
                self.assertIsNone(summary["q"])

    def test_failed_control_never_checked(self):
        with self.db() as db:
            claim=db.reserve(**A)
            db.finish(claim,status="control_failed",evidence=pin("deny"),wall_ms=1,cpu_ms=1,controls_passed=False)
            self.assertRaises(LedgerError,db.reserve,**dict(A,request=pin(99)))
            self.assertEqual(db.summary()["window_status_counts"]["control_failed"],1)

    def test_overrun_preserved_and_frozen(self):
        with self.db() as db:
            claim=db.reserve(**A)
            result=db.finish(claim,**dict(OK,wall_ms=501))
            self.assertEqual(db.lookup(A["request"])["status"],"overrun")
            self.assertEqual(db.summary()["charged_wall_ms"],501)
            self.assertRaises(LedgerError,db.reserve,**dict(B,wall_ms=1))
            seal=db.close_window()
            self.assertRaises(LedgerError,db.result_pin,result,closure=seal)

    def test_sealed_no_dependency_before_or_after(self):
        with self.db() as db:
            token=db.reserve(**A)
            receipt=db.finish(token,**OK)
            self.assertRaises(LedgerError,db.result_pin,receipt,closure=pin("fake"))
            for mode in ("sealed","cooperative"):
                self.assertRaises(LedgerError,db.reserve,**dict(B,mode=mode,depends_on=receipt))
            seal=db.close_window()
            self.assertEqual(db.close_window(),seal)
            self.assertEqual(db.result_pin(receipt,closure=seal),OK["result"])
            self.assertRaises(LedgerError,db.reserve,**B)
            self.assertEqual(db.finish(token,**OK),receipt)

    def test_context_mode_cannot_flip_in_flight_or_after_restart(self):
        shared_arm=pin("same arm")
        initial=dict(A,arm=shared_arm)
        switched=dict(initial,request=B["request"],mode="cooperative")
        with self.db() as db, self.db() as other:
            first=db.reserve(**initial)
            self.assertRaisesRegex(LedgerError,"context mode",other.reserve,**switched)
            self.assertEqual(other.verify(),first)
            self.assertEqual(other.summary()["window_in_flight"],1)
            db.finish(first,**OK)
        with self.db() as db:
            before=db.summary()
            for change in ({},dict(arm=pin("different arm")),dict(stage="judge"),dict(case=pin("other case"))):
                self.assertRaisesRegex(LedgerError,"context mode",db.reserve,**dict(switched,**change))
            self.assertEqual(db.summary(),before)
            self.assertIsNone(db.lookup(switched["request"]))
            db.reserve(**dict(switched,context=pin("cooperative context")))
            self.assertEqual(db.summary()["window_in_flight"],1)

    def test_cooperative_mode_stays_bound_after_withdrawal(self):
        with self.db() as db:
            first=db.reserve(**dict(A,mode="cooperative"))
            db.withdraw(first)
            self.assertRaisesRegex(LedgerError,"context mode",db.reserve,**B)
            db.reserve(**dict(B,mode="cooperative"))
            self.assertEqual(db.summary()["window_in_flight"],1)

    def test_dependency_requires_same_case_stage_context(self):
        with self.db() as db:
            first=db.reserve(**dict(A,mode="cooperative"))
            receipt=db.finish(first,**OK)
            req=dict(B,mode="cooperative",depends_on=receipt)
            for drift in (dict(case=pin("other")),dict(stage="replay"),dict(context=pin("wrong")),
                          dict(mode="sealed"),dict(depends_on=pin("missing"))):
                self.assertRaises(LedgerError,db.reserve,**dict(req,**drift))
            db.reserve(**req)
            self.assertEqual(db.summary()["window_status_counts"]["cooperative_dependencies"],1)
            self.assertEqual(db.summary()["admissions"],0)

    def test_no_budget_reset_or_rewind(self):
        with self.db() as db:
            head=db.verify()
            db.reserve(**A)
            self.assertRaises(LedgerError,db.verify,head)
        self.assertRaises(LedgerError,self.db,wall_cap_ms=1001)
        self.assertRaises(LedgerError,self.db,cooldown_ms=0)
        with self.db() as db:
            self.assertEqual(db.summary()["reserved_wall_ms"],500)

    def test_clock_regression(self):
        with self.db() as db, patch("ledger.store._now",return_value=2):
            self.assertRaises(LedgerError,db.reserve,**A)

    def test_concurrent_controller(self):
        with self.db() as db:
            db.verify()
        barrier=threading.Barrier(2)
        def claim(i):
            with self.db() as d:
                barrier.wait(timeout=10)
                try:
                    return d.reserve(**dict(A,request=pin(i)))
                except LedgerError:
                    return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            values=list(pool.map(claim,[1,2]))
        self.assertEqual(sum(bool(v) for v in values),1)
        with self.db() as db:
            self.assertEqual(db.summary()["window_in_flight"],1)
            self.assertEqual(db.verify(),next(v for v in values if v))

    def test_direct_mutation_and_tamper(self):
        with self.db() as db:
            db.reserve(**A)
        conn=sqlite3.connect(self.path,isolation_level=None)
        try:
            self.assertRaises(sqlite3.IntegrityError,conn.execute,"DELETE FROM receipts")
            self.assertRaises(sqlite3.IntegrityError,conn.execute,"UPDATE receipts SET at=1")
            conn.execute("INSERT INTO receipts VALUES(3,'wrong','withdrawn',1,'{}','broken')")
        finally:
            conn.close()
        self.assertRaises(LedgerError,self.db)

    def test_path_and_types(self):
        for path in ("relative.db",ROOT/"temp.db",self.path.with_suffix(".txt")):
            self.assertRaises(LedgerError,Ledger,path,**LIMITS)
        for changes in (dict(cpu_cap_ms=True),dict(case_wall_cap_ms=1300),dict(cooldown_ms=-1)):
            self.assertRaises(LedgerError,self.db,**changes)
        for data in ({1:"x"},(1,),float("nan"),float("inf")):
            self.assertRaises(LedgerError,pin,data)

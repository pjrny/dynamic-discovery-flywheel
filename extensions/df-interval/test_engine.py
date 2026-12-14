"""Fault injection on disposable generated tasks only."""
from pathlib import Path
import sys, unittest, json, sqlite3, tempfile
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from exercise import run_one
from engine import *
from engine.contract import verify_plan

class Clock:
    def __init__(self):self.t=1000000
    def __call__(self):return self.t
    def tick(self,amount=250):self.t+=amount

class ScheduleChecks(unittest.TestCase):
    def setUp(self):
        self.plan=make_plan()
        self.clock=Clock()
        self.space=tempfile.TemporaryDirectory()
        self.addCleanup(self.space.cleanup)
        self.path=Path(self.space.name)/'a.sqlite'
        self.db=self.open()
    def open(self,mode='cooperative',expected=None):
        s=Scheduler(self.path,self.plan,mode,clock=self.clock,expected=expected)
        self.addCleanup(s.db.close)
        return s
    def blocked(self,fn,*args):
        with self.assertRaises(Hold):fn(*args)
    def test_pending(self):
        a=self.db.reserve(0,'first')
        second=self.open()
        self.blocked(second.reserve,0,'first')
        self.assertTrue(second.progress(0,'first')['pending'])
        r=self.db.execute(a);claim=second.settle(r,8,4)
        self.assertEqual(claim,self.db.settle(r,8,4))
        self.blocked(self.db.settle,r,9,4)
        self.blocked(self.db.settle,dict(r,values=[[],[]]),8,4)
        self.assertEqual(self.db.reserve(0,'first')['bounds'],[2,4])
    def test_profile_reopen(self):
        head=self.db.progress(0,'first')['head']
        self.blocked(self.open,'sealed')
        run_one(self.db,0,'first')
        self.blocked(self.open,'cooperative',head)
        bad=deepcopy(self.plan)
        bad['parts']['governance']=token()
        self.blocked(verify_plan,bad)
    def test_bad_hint_matrix(self):
        s=self.db;h=run_one(s,0,'first')
        tip=s.issue_hint(h,0,'second')
        old=s.progress(0,'second')
        errors=[dict(context=token()),dict(width=1),dict(width=True),dict(role='first'),dict(i=1),
                dict(source=token()),dict(challenge=token()),dict(profile=token()),dict(method=token()),
                dict(measurement=token()),dict(axiom=token()),dict(score=1),dict(approval=True)]
        for mod in errors:
            with self.subTest(change=list(mod)):
                self.blocked(s.use_hint,dict(tip,**mod))
                self.assertEqual(old,s.progress(0,'second'))
        s.use_hint(tip)
        result=s.progress(0,'second')
        self.blocked(s.use_hint,tip)
        self.assertEqual(result,s.progress(0,'second'))
    def test_withdrawn_receiver(self):
        s=self.db;h=run_one(s,0,'first')
        tip=s.issue_hint(h,0,'second')
        s.withdraw(0,'second')
        self.blocked(s.use_hint,tip)
        self.blocked(s.reserve,0,'second')
    def test_source_withdrawn_after_hint(self):
        s=self.db;h=run_one(s,0,'first');s.use_hint(s.issue_hint(h,0,'second'))
        card=s.reserve(0,'second')
        s.withdraw(0,'first')
        self.blocked(s.settle,audit_result(card),14,8)
        self.assertEqual(s.progress(0,'second')['stop'],'source_withdrawn')
        self.assertEqual(s.report(s.close())['charged_ms'],208)
    def test_inflight_recipient(self):
        s=self.db;h=run_one(s,0,'first');s.reserve(0,'second')
        self.blocked(s.use_hint,s.issue_hint(h,0,'second'))
        self.blocked(s.close)
    def test_late_source(self):
        s=self.db;h=run_one(s,0,'first')
        for _ in range(7):run_one(s,0,'first')
        self.blocked(s.use_hint,s.issue_hint(h,0,'second'))
    def test_controls(self):
        s=self.db;msg=s.execute(s.reserve(0,'first'))
        msg['controls']=[]
        stop=s.settle(msg,8,4)
        self.blocked(s.issue_hint,stop,0,'second')
        self.blocked(s.reserve,1,'second')
        out=s.report(s.close())
        self.assertEqual(out['counts']['control_failed'],1)
        self.assertFalse(out['anchors'])
    def test_partial_cost_and_resume(self):
        s=self.db;msg=s.execute(s.reserve(0,'first'))
        event=dict(msg,values=msg['values'][:1],state='timeout')
        saved=s.settle(event,12,8)
        checkpoint=s.progress(0,'first')
        other=self.open(expected=checkpoint['head'])
        self.assertEqual(saved,other.settle(event,12,8))
        self.assertEqual(checkpoint['processed'],1)
        self.blocked(other.reserve,0,'first')
        run_one(other,2,'first')
        self.clock.tick()
        part=other.reserve(0,'first')
        self.assertEqual(part['bounds'],[1,3])
        other.settle(other.execute(part),8,4)
        self.assertEqual(other.progress(0,'first')['processed'],3)
        record=other.report(other.close())
        self.assertEqual(record['charged_ms'],28)
        self.assertFalse(record['lanes'][0]['complete'])
        self.assertIsNone(record['lanes'][0]['output'])
        self.assertIsNone(record['scientific_q'])
    def test_throttles(self):
        s=self.db
        for kind in ('model_throttle','ssd_throttle','timeout'):
            card=s.reserve(0,'first')
            self.assertEqual(card['bounds'],[0,2])
            s._start_once(card)
            s.settle(dict(grant=card['grant'],card_pin=pin(card),values=[],controls=[],state=kind),12,0)
            self.blocked(s.reserve,0,'first')
            self.clock.tick()
        self.blocked(s.reserve,0,'first')
        run_one(s,1,'first')
        res=s.report(s.close())
        self.assertEqual(res['lanes'][0]['stop'],'attempt_limit')
        self.assertEqual(res['charged_ms'],44)
        self.assertEqual([res['counts'][k] for k in ('timeout','model_throttle','ssd_throttle')],[1,1,1])
    def test_missing_delivery(self):
        s=self.db;msg=s.reserve(2,'second')
        check=s.progress(2,'second')
        with self.assertRaises(Hold):
            s.reconcile_unknown(2,'second',expected_head=token(),fence=check['fence'],worker_terminal=True)
        s.reconcile_unknown(2,'second',expected_head=check['head'],fence=check['fence'],worker_terminal=True)
        self.blocked(s.settle,audit_result(msg),8,4)
        self.blocked(s.reserve,2,'second')
        self.assertEqual(s.report(s.close())['charged_ms'],200)
    def test_disagreement(self):
        s=self.db;msg=s.execute(s.reserve(0,'first'))
        msg['values'][1]=[[-1,10]]
        event=s.settle(msg,8,4)
        self.blocked(s.report,event)
        self.blocked(s.reserve,0,'second')
        result=s.report(s.close())
        self.assertEqual(result['counts']['disagreement'],1)
        self.assertEqual(result['lanes'][0]['coverage'],0)
        self.assertIsNone(result['scientific_q'])
    def test_overrun(self):
        s=self.db
        run_one(s,0,'first',201)
        self.blocked(s.reserve,2,'second')
        self.assertEqual(s.report(s.close())['counts']['overrun'],1)
    def test_tamper(self):
        s=self.db;run_one(s,0,'first');seal=s.close()
        with self.assertRaises(sqlite3.DatabaseError):
            s.db.execute('UPDATE events SET head=? WHERE seq=1',(token(),))
        s.db.execute('DROP TRIGGER guard_UPDATE')
        s.db.execute('UPDATE events SET head=? WHERE seq=1',(token(),))
        self.blocked(s.verify,seal)
    def test_issued_card(self):
        s=self.db;card=s.reserve(0,'first')
        self.assertEqual(set(card),{'grant','bounds','inputs','controls'})
        self.blocked(audit_result,dict(card,prior=[]))
        raw=s.execute(card)
        for bad in (dict(raw,grant=token()),dict(raw,values=[]),dict(raw,extra=1)):
            self.blocked(s.settle,bad,8,4)
        self.blocked(s.settle,raw,1,2)
        s.settle(raw,8,4)
    def test_unrelated_grants(self):
        s=self.db;a=s.reserve(0,'first');b=s.reserve(1,'first')
        # Reject a mismatched envelope before touching the other target.
        old=s.progress(1,'first')
        self.blocked(s.settle,dict(audit_result(a),grant=b['grant']),8,4)
        self.assertEqual(old,s.progress(1,'first'))
    def test_equal_answer_altered_problem(self):
        s=self.db
        card=s.reserve(0,'first')
        original=s.execute(card)
        before=s.progress(0,'first')
        alt=deepcopy(card)
        # Remove a non-winning edge, preserving the chosen optimum.
        extra=next(e for e in alt['inputs'][0]['edges'] if e not in original['values'][0])
        alt['inputs'][0]['edges'].remove(extra)
        for other in (alt,dict(card,bounds=[2,4])):
            reply=audit_result(other)
            self.assertEqual(original['values'],reply['values'])
            self.blocked(s.execute,other)
            self.blocked(s.settle,reply,8,4)
        self.blocked(audit_result,dict(card,bounds=[100,102]))
        self.blocked(s.settle,dict(original,card_pin=token()),8,4)
        self.assertEqual(before,s.progress(0,'first'))
        s.settle(original,8,4)
        self.blocked(s.execute,card)

    def test_recovered_fast_attempt(self):
        s=self.db
        card=s.reserve(0,'first')
        s._start_once(card)
        s.settle(dict(grant=card['grant'],card_pin=pin(card),values=[],controls=[],state='timeout'),200,100)
        self.clock.tick()
        h=run_one(s,0,'first')
        self.blocked(s.use_hint,s.issue_hint(h,0,'second'))
        self.assertEqual(s.progress(0,'second')['scheduled_width'],2)
        result=s.report(s.close())
        self.assertFalse(result['anchors'][h]['initial'])
        self.assertEqual(result['charged_ms'],208)

    def test_recovery_lost_grant(self):
        s=self.db
        s.reserve(2,'first')
        p=s.progress(2,'first')
        other=self.open(expected=p['head'])
        for h,f,t in [(p['head'],0,True),(p['head'],1,False),(p['head'],True,True)]:
            with self.assertRaises(Hold):
                other.reconcile_unknown(2,'first',expected_head=h,fence=f,worker_terminal=t)
        run_one(s,1,'first')
        with self.assertRaises(Hold):
            other.reconcile_unknown(2,'first',expected_head=p['head'],fence=1,worker_terminal=True)
        p=other.progress(2,'first')
        other.reconcile_unknown(2,'first',expected_head=p['head'],fence=p['fence'],worker_terminal=True)
        self.blocked(s.reserve,2,'first')
        self.assertEqual(s.progress(2,'first')['stop'],'unknown_delivery')
        r=s.report(s.close())
        self.assertEqual((r['charged_ms'],r['charged_cpu']),(208,404))
        self.assertEqual(r['counts']['interrupted'],1)

    def test_dependencies_and_lineage(self):
        s=self.db
        h=run_one(s,0,'first')
        s.use_hint(s.issue_hint(h,0,'second'))
        run_one(s,0,'second')
        run_one(s,0,'second')
        r=s.report(s.close())
        self.assertEqual(r['counts']['cooperative_dependencies'],1)
        self.assertEqual(r['lanes'][1]['linked_claims'],2)
        self.assertEqual(r['lanes'][1]['charged_ms'],28)
        self.assertEqual(r['lanes'][1]['dependency'],h)
        self.assertEqual(r['charged_ms'],36)

    def test_effective_limits_and_durable_cap(self):
        s=self.db
        h=run_one(s,0,'first')
        ctx=s.report(s.close())['anchors'][h]['context']
        path=self.path.parent/'limit.sqlite'
        with Scheduler(path,self.plan,'cooperative','cap',clock=self.clock) as w:
            c=run_one(w,0,'first',200)
            run_one(w,0,'first',200)
            pending=w.execute(w.reserve(0,'second'))
            before=w.progress(0,'first')
            self.blocked(w.reserve,0,'first')
            after=w.progress(0,'first')
            self.assertNotEqual(before['head'],after['head'])
            self.assertEqual(after['stop'],'capacity')
        with Scheduler(path,self.plan,'cooperative','cap',expected=after['head'],clock=self.clock) as w:
            self.blocked(w.reserve,0,'first')
            self.assertEqual(after,w.progress(0,'first'))
            w.settle(pending,8,4)
            self.blocked(w.reserve,0,'second')
            run_one(w,1,'second')
            rep=w.report(w.close())
            self.assertNotEqual(ctx,rep['anchors'][c]['context'])
            self.assertEqual(rep['charged_ms'],416)
            self.assertEqual(len(rep['capacity_stops']),1)
            self.assertEqual(rep['capacity_stops'][0]['reserved'],200)
            self.assertTrue(all(x['stop']=='capacity' for x in rep['lanes'][:2]))
            self.assertIsNone(rep['lanes'][2]['stop'])

    def test_repeated_start_and_false_return(self):
        s=self.db
        card=s.reserve(0,'first')
        self.blocked(s.settle,audit_result(card),8,4)
        other=self.open()
        raw=other.execute(card)
        check=s.progress(0,'first')
        self.assertTrue(check['dispatched'])
        self.blocked(s.execute,card)
        again=self.open(expected=check['head'])
        self.blocked(again.execute,card)
        again.settle(raw,8,4)
        self.assertEqual(again.report(again.close())['dispatches'],1)

    def test_retry_dependency_units(self):
        s=self.db
        h=run_one(s,0,'first')
        s.use_hint(s.issue_hint(h,0,'second'))
        c=s._start_once(s.reserve(0,'second'))
        s.settle(dict(grant=c['grant'],card_pin=pin(c),values=[],controls=[],state='timeout'),200,100)
        self.clock.tick()
        run_one(s,0,'second')
        r=s.report(s.close())
        self.assertEqual(r['unique_links'],1)
        self.assertEqual(r['linked_attempts'],2)
        self.assertEqual(r['counts']['cooperative_dependencies'],2)
        self.assertEqual(r['charged_ms'],222)

    def test_refuse_unstarted_reservation_after_cap(self):
        with Scheduler(self.path.parent/'cap.sqlite',self.plan,'cooperative','cap',clock=self.clock) as w:
            run_one(w,0,'first',200)
            run_one(w,0,'first',200)
            card=w.reserve(0,'second')
            self.assertFalse(w.check_capacity(0))
            self.blocked(w.execute,card)
            p=w.progress(0,'second')
            w.reconcile_unknown(0,'second',expected_head=p['head'],fence=p['fence'],worker_terminal=True)
            rep=w.report(w.close())
            self.assertEqual(rep['capacity_stops'][0]['in_flight'],0)
            self.assertEqual(rep['charged_ms'],600)

    def test_sealed(self):
        self.path=self.path.parent/'separate.sqlite'
        s=self.open('sealed')
        h=run_one(s,0,'solo');self.blocked(s.issue_hint,h,0,'solo')
        self.blocked(s.use_hint,{})
        self.blocked(s.report,h)
        self.blocked(s.reserve,1,'first')
        seal=s.close()
        self.blocked(s.reserve,0,'solo')
        self.assertEqual(s.close(),seal)
        self.assertEqual(s.report(seal)['admissions'],0)

if __name__=='__main__':unittest.main(verbosity=2)

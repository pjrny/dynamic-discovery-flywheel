from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import unittest
from review import *


def example(**replace):
    return dict(dict(zip(COLUMNS, ('A','PARK',.5,'sampled',None,None,'SIM','edition','record'))), **replace)


class TestReview(unittest.TestCase):
    def test_literal(self):
        self.assertEqual(cell_diff([['03','1/1','2.5']], [['03','1/1','2.5']]), [])
    def test_type_loss(self):
        self.assertEqual(cell_diff([['03','1/1','2.5']], [[3,45830,2.5]]),
                         [(1,1,'type'),(1,2,'type'),(1,3,'type')])
    def test_values(self):
        self.assertEqual(cell_diff([['a']], [['b']]), [(1,1,'value')])
    def test_rect(self):
        for a,b in (([],[]),([['a']],[[]]),([['a']],[]),([[1]],[['1']])):
            self.assertRaises(ValueError,cell_diff,a,b)
    def test_duplicate(self):
        self.assertEqual(reconcile(['A'], [example(), example()])['retries'],1)
    def test_conflict(self):
        self.assertEqual(reconcile(['A'],[example(), example(q=0),example()])['conflicting'],1)
    def test_false_grade(self):
        for x in [True,False,None,0.2,float('nan')]:
            self.assertIn('grade',row_issues(example(q=x)))
    def test_desk(self):
        self.assertEqual(row_issues(example(verdict='DESK',q=None,completeness_tag='n/a')),[])
        self.assertIn('desk-grade', row_issues(example(verdict='DESK',q=0)))
    def test_zero(self):
        self.assertFalse(row_issues(example(q=0)))
    def test_scope(self):
        for t in ['exact','interval-enclosure','',None]:
            self.assertIn('unmapped-tag',row_issues(example(completeness_tag=t)))
    def test_measurement(self):
        self.assertIn('incomplete-margin',row_issues(example(margin_statistic=1)))
        self.assertIn('margin-scope',row_issues(example(evaluator_family='ENUM',margin_statistic=0,margin_threshold=2)))
    def test_count(self):
        self.assertEqual(row_issues(example(run_count=1)),[])
        self.assertIn('count',row_issues(example(run_count=True)))
    def test_header(self):
        self.assertEqual(row_issues(example(extra=0)),['columns'])
    def test_foreign(self):
        self.assertRaises(ValueError,reconcile,['A'],[example(pool_id='B')])
    def test_excluded(self):
        self.assertRaises(ValueError,reconcile,['A'],[example()],['A'])
    def test_duplicate_roster(self):
        self.assertRaises(ValueError,reconcile,['A','A'],[])
    def test_totals(self):
        result=reconcile(['A','B','C'],[example()],['B'])
        self.assertEqual([result[k] for k in ['excluded','returned','missing','jobs','admission','can_open']],[1,1,1,0,False,False])
    def test_unknowns(self):
        self.assertEqual(conflict({},{}),list(PINS))
        self.assertEqual(conflict({'governance':'V2'},{'governance':'V2'}),list(PINS))
    def test_pin_changes(self):
        a=dict.fromkeys(PINS,'ab'*32)
        for k in PINS:
            self.assertEqual(review_pair(a,dict(a,**{k:'cd'*32}),{})['fields'],[k])
    def test_fail_closed(self):
        a=dict.fromkeys(PINS,'ab'*32)
        ok={k:True for k in 'permission precommit separated no_exposure controls_pass reproduced complete authorized_open matched_input'.split()}
        for k in ok:
            self.assertEqual(review_pair(a,a,dict(ok,**{k:1}))['status'],'hold-evidence')
        self.assertEqual(review_pair(a,a,ok),dict(status='review-only',admission=False))


if __name__=='__main__':
    unittest.main()

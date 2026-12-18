import unittest, tempfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from learning import *
from engine import Hold

class Tests(unittest.TestCase):
    def setUp(self):self.p,self.l,self.r,self.y=fixture()
    def score(self):
        return evaluate(self.p,self.l,self.r,self.y,{pin(x) for x in (self.p,self.l,self.r,self.y)})
    def test_loss_visible(self):
        x=self.score()
        a=x['assessment']
        self.assertLess(a['calibration']['brier'][1],a['calibration']['brier'][0])
        self.assertGreater(a['confirmation']['brier'][1],a['confirmation']['brier'][0])
        self.assertEqual(a['confirmation']['changes']['loss'],2)
        self.assertFalse(x['prompt_change'])
        self.assertIsNone(x['scientific_q'])
    def test_missing_exposed_disagreed(self):
        x=self.score()['assessment']['confirmation']
        self.assertEqual(x['paired'],3)
        self.assertEqual(x['attempt_ms'],[14,21])
        self.assertEqual(dict(x['excluded']),dict(incomplete=1,exposed=1,control_or_verification=1,label_disagreement=1))
    def test_no_exposure_scoring(self):
        for x in self.l['rows']:x['exposed']=True
        self.assertEqual(self.score()['assessment']['confirmation']['brier'],[None,None])
    def test_stale(self):
        self.r['rows'][1]['prompt']=self.p['baseline']
        self.assertRaises(Hold,self.score)
    def test_impute(self):
        self.r['rows'][2]['answer']=False
        self.assertRaises(Hold,self.score)
    def test_label(self):
        self.y['entries'][0]['truth']=True
        self.assertRaises(Hold,self.score)
    def test_wrong_vote(self):
        self.r['rows'][3]['confidence_bp']=True
        self.assertRaises(Hold,self.score)
    def test_reviewer_overlap(self):
        self.p['actors']['auditor']=self.p['actors']['labeler']
        self.assertRaises(Hold,self.score)
    def test_split_overlap(self):
        self.p['examples'][6]['dependency']=self.p['examples'][0]['dependency']
        self.assertRaises(Hold,self.score)
    def test_extra_keys(self):
        self.r['rows'][3]['q']=1
        self.assertRaises(Hold,self.score)
    def test_denied(self):
        self.assertRaises(Hold,evaluate,self.p,self.l,self.r,self.y,{pin(x):False for x in (self.p,self.l,self.r,self.y)})
    def test_immutable(self):
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/'study.json'
            sha=commit(file,self.p)
            self.assertEqual(read(file,sha),self.p)
            self.assertRaises(FileExistsError,commit,file,self.r)
            self.assertRaises(Hold,read,file,pin(self.r))

if __name__=='__main__':unittest.main(verbosity=2)

"""Check source attribution and the read-only review boundary."""
from pathlib import Path
import tempfile,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from engine import Hold, Scheduler, make_plan, pin

class Screen(unittest.TestCase):
    def test_screen(self):
        with tempfile.TemporaryDirectory() as t, Scheduler(Path(t)/'review.sqlite',make_plan(),'cooperative') as s:
            raw=s.execute(s.reserve(0,'first'))
            h=s.settle(raw,8,4)
            row={'kind':'checked','receipt':h}
            inputs=[dict(row,kind=k) for k in ['archival','projection','bogus','checked']]+[dict(row,receipt=pin('foreign'))]
            before=s.progress(0,'second')
            self.assertEqual(s.screen(inputs),dict(head=before['head'],decisions=[
                'prior_exposure','derived_view','unknown_type','eligible','unknown_receipt']))
            for bad in [None,dict(row,text='forbidden'),dict(row,receipt=True),dict(row,kind=1)]:
                with self.assertRaises(Hold):s.screen([row,bad])
            self.assertEqual(s.progress(0,'second'),before)
            s.withdraw(0,'first')
            self.assertEqual(s.screen([row])['decisions'],['ineligible'])
            s.close()
            self.assertEqual(s.screen([row])['decisions'],['ineligible'])

if __name__=='__main__':unittest.main(verbosity=2)

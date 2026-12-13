import json, secrets, unittest
import sys
from pathlib import Path
from unittest.mock import patch
if sys.flags.isolated:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import components, work, demo, read
from frameworks import check_history, binding, context, relation
from agents.worker import graph_check
from taxonomy import role_graph, blind, identity, extension, map_status, cover, pin

class Controls(unittest.TestCase):
    def test_historical(self):
        self.assertEqual(check_history()['unscored'],184)

    def test_history_mutation(self):
        data=read('benchmarks/archive.json')
        data['records'][0]['pool_id']='substitute'
        lock=read('frameworks/native.json')
        for bad in ((data,lock),(read('benchmarks/archive.json'),dict(lock,tree='substitute'))):
            with patch('pathlib.Path.read_bytes',side_effect=[json.dumps(x).encode() for x in bad]):
                with self.assertRaises(ValueError):
                    check_history()

    def test_release(self):
        x=components()
        table=read('frameworks/compatibility.json')['entries']
        key=binding(x,table)
        for field in x:
            with self.subTest(field=field),self.assertRaises(ValueError):
                binding(dict(x,**{field:pin('other')}),table)
        for state in ('unverified','incompatible','approved'):
            with self.assertRaises(ValueError):
                binding(x,{key:state})

    def test_missing_and_conflicting(self):
        x=components()
        spec=work()
        release=pin(x)
        for field in spec:
            with self.assertRaises(ValueError):
                context(release,dict(spec,**{field:None}))
            self.assertNotEqual(context(release,spec),context(release,dict(spec,**{field:pin('other')})))
        with self.assertRaises(ValueError):
            identity('ambiguous','1.0.0',None)
        self.assertNotEqual(identity('a','1.0.0',pin('axes')),identity('b','1.0.0',pin('axes')))
        with self.assertRaises(ValueError):
            extension(None,'example','2',{pin(1):pin(2)},pin(3))

    def test_direction(self):
        a,b,s,r=map(pin,range(4))
        row={'source':a,'target':b,'scope':s,'rule':r,'class':'exact','confidence':None,
             'evidence':pin(4),'reviewers':[pin(5),pin(6)],'calibration':None}
        allow={pin(row)}
        self.assertEqual(map_status(row,a,b,s,r,allow),'reviewed_for_this_direction')
        self.assertEqual(map_status(row,a,b,s,r,set()),'unmapped')
        with self.assertRaises(ValueError):
            map_status(row,a,b,s,r,{pin(row):False})
        for k in ['overlap','broader','narrower','conflict','unknown']:
            v=dict(row,**{'class':k})
            self.assertEqual(map_status(v,a,b,s,r,{pin(v)}),'unmapped')
        with self.assertRaises(ValueError):
            map_status(row,b,a,s,r,allow)
        with self.assertRaises(ValueError):
            map_status(dict(row,confidence=.99),a,b,s,r,allow)
        v=dict(row,evidence=None)
        self.assertEqual(map_status(v,a,b,s,r,{pin(v)}),'unmapped')

    def test_blind(self):
        a,b=pin('a'),pin('b')
        first,legend=blind([[a,1,b]],{a,b},secrets.token_bytes)
        second,_=blind([[a,1,b]],{a,b},secrets.token_bytes)
        self.assertTrue(set(legend.values())=={a,b} and first!=second)
        for s in [a,b,'name','reading','outcome']:
            self.assertNotIn(s,json.dumps(first))
        translated=role_graph(first)
        graph_check(translated)
        self.assertFalse(any(h in json.dumps(translated) for h in legend))
        for bad in (dict(first,score=1),blind([[a,3,b]],{a,b},secrets.token_bytes)[0],
                    {'edges':[['n',1,'m']]}):
            with self.assertRaises(ValueError):
                role_graph(bad)
        for graph in ([[a,1,b,'description']],[[a,True,b]],[[a,3,pin(2)]],[[a,1,b],[a,1,b]]):
            with self.assertRaises(ValueError):
                blind(graph,{a,b},secrets.token_bytes)

    def test_splits(self):
        for n in range(1,101):
            for w in (1,2,5,17):
                intervals=[[i,min(i+w,n)] for i in range(0,n,w)]
                self.assertTrue(cover(intervals[::-1],0,n))
                for bad in (intervals[:-1],intervals+intervals[:1]):
                    with self.assertRaises(ValueError):
                        cover(bad,0,n)

    def test_sealed(self):
        a=dict(context=pin(1),run=pin(2),arm=pin(3),artifact=pin(4),lineage=pin(5),
               complete=True,verified=True,dependencies=[],closed=True,mode='sealed',exposed=False)
        b=dict(a,arm=pin(6),run=pin(7),lineage=pin(8))
        allow={pin(1)}
        with self.assertRaises(ValueError):
            relation(a,b,{pin(1):False})
        self.assertEqual(relation(a,b,allow),'eligible_for_review')
        self.assertEqual(relation(a,dict(b,lineage=a['lineage']),allow),'dependent')
        for change in [dict(closed=False),dict(exposed=True),dict(context=pin(5)),dict(arm=a['arm']),
                       dict(complete=1),dict(verified=False),dict(dependencies=[pin(9)])]:
            with self.assertRaises(ValueError):
                relation(a,dict(b,**change),allow)
        self.assertEqual(relation(dict(a,mode='cooperative'),dict(b,mode='cooperative',
                        dependencies=[pin(9)]),allow),'dependent')

    def test_complete_round_trip(self):
        d=demo()
        self.assertEqual(d['value'],[[0,2],[1,3]])
        self.assertTrue(d['reply_recovered'])
        self.assertFalse(d['admitted'])
        self.assertEqual(d['telemetry']['window_in_flight'],0)

if __name__=='__main__':unittest.main(verbosity=2)

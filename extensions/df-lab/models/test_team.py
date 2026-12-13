from agents.worker import operation, parse, encode, pin, Hold
from models import consult
import unittest

def reference(raw):
    x=parse(raw)
    assert set(x)=={'request','brief','rules','input'}
    return encode({'request':x['request'],'answer':operation(x['brief']['role'],x['input'])})

class Team(unittest.TestCase):
    def test_single(self):
        data=consult(reference,pin('synthetic'))
        self.assertEqual((data['state'],len(data['records']),data['model_lineages']),('review',7,1))
        self.assertFalse(data['independent'])
    def test_dissent(self):
        def dissent(raw):
            return encode({'request':parse(raw)['request'],'answer':{'gap':True}})
        data=consult(reference,pin('a'),{'blind_audit':(dissent,pin('b'))})
        self.assertEqual((data['model_lineages'],data['state'],data['admits']),(2,'held',0))
    def test_refusal(self):
        for reply in (b'{}',b'{"request":1,"request":2}',b'{"grade":1}',b'[]'):
            with self.assertRaises(Hold):
                consult(lambda _:reply,pin('x'))
        with self.assertRaises(Hold):
            consult(reference,pin('x'),{'governance':(reference,pin('y'))})
    def test_leak(self):
        def extra(raw):
            msg=parse(reference(raw))
            msg['answer']['grade']=1
            return encode(msg)
        with self.assertRaises(Hold):
            consult(extra,pin('x'))
if __name__=='__main__':unittest.main()

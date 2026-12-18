"""Local, generated graph controls for the checked handoff. No input or network adapter."""
from pathlib import Path
import sys, json, tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from engine.contract import make_plan, verify_plan, ROOT, pin, need
from engine import Scheduler, Hold

def run(root,plan,mode):
    path=root/(mode+'.sqlite')
    first='first' if mode=='cooperative' else 'solo'
    def send(i,role,automatic=False):
        card=s.reserve(i,role)
        reply=s.execute(card)
        n=len(reply['values'])
        if automatic:return s.accept(reply,2+3*n,n*2)
        return s.settle(reply,2+3*n,n*2)
    with Scheduler(path,plan,mode) as s:
        lead=send(0,first,True)
        need(lead['applied']==(mode=='cooperative'),'initial eligibility')
        status=s.progress(0,first)
        need(status['processed']==2 and status['remaining']==14,'premature close')
        peer='second' if mode=='cooperative' else first
        start=s.progress(0,peer)
        need(start['scheduled_width']==(4 if mode=='cooperative' else 2),'width')
        send(1,first)
        need(s.progress(1,first)['processed']==2,'unrelated lane')
        if mode=='cooperative':
            send(0,peer)
            need(s.progress(0,peer)['processed']==4 and s.progress(0,first)['remaining']==14,'handoff')
        for i,role in [(0,peer),(1,first),(0,first)]:
            while s.progress(i,role)['remaining']:send(i,role)
        seal=s.close()
    with Scheduler(path,plan,mode,expected=seal) as s:
        r=s.report(seal)
        s.verify(seal)
        rows={(x['group'],x['role']):x for x in r['lanes']}
        need(not r['admissions'] and not r['spend_usd'] and not r['conflicts'] and r['scientific_q'] is None,'authority')
        return dict(source=rows[0,first],subject=rows[0,peer],unrelated=rows[1,first],
                    peer_width=start['scheduled_width'],remaining_at_decision=status['remaining'],
                    link_count=r['unique_links'],seal=seal,anchor=r['anchors'][lead['receipt']])

def demonstrate(plan):
    with tempfile.TemporaryDirectory() as folder:
        a,b=[run(Path(folder),plan,m) for m in ('cooperative','sealed')]
    rows=[a['source'],a['subject'],b['subject']]
    need(all(x['complete'] and x['coverage']==16 for x in rows) and
         len({x['output'] for x in rows})==1 and a['unrelated']['output']==b['unrelated']['output'],'incomplete or changed')
    need([x['charged_ms'] for x in rows]==[64,56,64] and [x['claims'] for x in rows]==[8,4,8]
         and a['link_count']==1 and b['link_count']==0,'accounting or lineage')
    return dict(protocol=pin(plan),mode='synthetic',scope=16,source_remaining=14,outputs_equal=True,unrelated_equal=True,
                cooperative=a,sealed=b,scientific_q=None,admissions=0,spend_usd=0)

if __name__=='__main__':
    plan=make_plan()
    if sys.argv[1:]==['freeze']:
        with (ROOT/'protocol.json').open('xb') as out:out.write((json.dumps(plan,sort_keys=True,indent=2)+'\n').encode())
        verify_plan(plan)
        print(pin(plan))
    elif sys.argv[1:]==['demo']:
        verify_plan(plan)
        print(json.dumps(demonstrate(plan),sort_keys=True))
    else:raise SystemExit('use freeze once, then demo')

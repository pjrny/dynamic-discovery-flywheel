"""Bounded development replay. No native experiments or external runtimes."""
from pathlib import Path
import json,sys,tempfile
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
from engine import Scheduler, make_plan, audit_result, Hold, pin
from engine.contract import verify_plan, need, token

def run_one(s,i,role,ms=None):
    card=s.reserve(i,role)
    output=s.execute(card)
    width=len(output['values'])
    return s.settle(output,ms or (2+3*width),2*width)

def schedule(plan,root,peer=True):
    path=root/('coop.sqlite' if peer else 'fixed.sqlite')
    mode='cooperative' if peer else 'sealed'
    role='second' if peer else 'solo'
    with Scheduler(path,plan,mode) as db:
        if peer:
            event=run_one(db,0,'first')
            source=db.progress(0,'first')
            before=db.progress(0,role)
            tip=db.issue_hint(event,0,role)
            db.use_hint(tip)
            after=db.progress(0,role)
            need(source['processed']==2 and source['remaining']==14 and not source['closed'] and
                 before['scheduled_width']==2 and after['scheduled_width']==4 and after['dependency']==event,'late hint')
            run_one(db,1,role)
            need(db.progress(0,'first')['processed']==2,'unrelated blocked')
            first=run_one(db,0,role)
            early=dict(source_receipt=event,source_at_handoff=source,recipient_before=before,recipient_after=after,
                        next_receipt=first,hint=tip,unrelated_scope_advanced=db.progress(1,role)['processed'])
        else:early=None
        head=db.progress(0,role)['head']
    with Scheduler(path,plan,mode,expected=head) as db:
        for actor in (['first','second'] if peer else ['solo']):
            for i in range(3):
                while db.progress(i,actor)['remaining']:
                    run_one(db,i,actor)
        seal=db.close()
        count=db.verify(seal)
        report=db.report(seal)
        need(all(row['complete'] for row in report['lanes']),'partial')
        return dict(transition=early,journal_events=count,report=report)

def cap(plan,root):
    path=root/'stop.sqlite'
    with Scheduler(path,plan,'cooperative','cap') as s:
        run_one(s,0,'first',200)
        left=s.reserve(0,'first')
        right=s.reserve(0,'second')
        # Mark both starts durably, then withhold both deliveries across the restart.
        pending=[s.execute(left),s.execute(right)]
        check=s.progress(0,'first')
    with Scheduler(path,plan,'cooperative','cap',expected=check['head']) as s:
        # This attempts unreserved work in another group while two claims remain live.
        # Its own budget must remain available.
        need(not s.check_capacity(0),'should stop at capacity')
        other=run_one(s,1,'second')
        for reply in pending:
            receipt=s.settle(reply,200,100)
            need(s.settle(reply,200,100)==receipt,'duplicate')
            try:s.reserve(0,'first')
            except Hold as err:need('capacity' in str(err),'wrong refusal')
            else:raise ValueError('exceeded budget')
        seal=s.close()
        result=s.report(seal)
        need(result['charged_ms']==608 and [row['coverage'] for row in result['lanes'][:2]]==[4,2],'cap totals')
        lanes=[r for r in result['lanes'] if r['group']==0]
        progress=[r['coverage'] for r in lanes]
        stop,=result['capacity_stops']
        need(all(r['stop']=='capacity' and not r['complete'] and r['output'] is None for r in lanes)
              and stop['charged']==200 and stop['reserved']==400 and stop['in_flight']==2,'cap semantics')
        return dict(stopped_in_flight=stop['in_flight']>0,partial_by_worker=progress,distinct_checked_positions=max(progress),
                    outstanding_positions=plan['policy']['range'][1]-max(progress),
                    charged_ms_for_shared_problem=sum(r['charged_ms'] for r in lanes),model='synthetic accounting',
                    unrelated=other,journal=seal,stop=stop,report=result,mathematical_negative=False)

def check(root):
    plan=make_plan()
    verify_plan(plan)
    a=schedule(plan,root,False);b=schedule(plan,root)
    def pick(s,role):
        return [u for u in s['report']['lanes'] if u['role']==role]
    fixed=pick(a,'solo');recipient=pick(b,'second');donor=pick(b,'first')
    for x,y,z in zip(fixed,recipient,donor,strict=True):
        need(x['output']==y['output']==z['output'] and x['coverage']==y['coverage']==z['coverage']==16,'drift')
    need(len(recipient[0]['intervals'])==4 and len(fixed[0]['intervals'])==8 and
         [x['width'] for x in recipient]==[4,2,2] and all(x['width']==2 for x in fixed+donor),'profile')
    need(a['report']['charged_ms']==192 and b['report']['charged_ms']==376,'budget')
    totals=lambda k:[sum(row[k] for row in lane) for lane in (fixed,recipient)]
    dependencies=sum(x['dependency'] is not None for x in recipient)
    need(dependencies==b['report']['counts']['cooperative_dependencies']==b['report']['unique_links']==1 and
         totals('claims')==[24,20] and totals('charged_ms')==[192,184] and
         a['report']['counts']['cooperative_dependencies']==0,'unexpected costs or dependencies')
    return dict(schema='interval-review/3',evidence='synthetic',registered=pin(plan),
        record_units='injected integer milliseconds, no empirical speed claim',
        fixed=a,sharing=b,cap=cap(plan,root),same_ordered_outputs=sum(u['coverage'] for u in fixed),recipient_claims=totals('claims'),
        recipient_modelled_cost=totals('charged_ms'),total_both_peer_cost=b['report']['charged_ms'],dependency_count=dependencies,independent_pairs=0,
        original_cases_solved=0,external_cost=0,admitted=False)

if __name__=='__main__':
    if sys.argv[1:]==['freeze']:
        with (BASE/'protocol.json').open('xb') as f:
            f.write((json.dumps(make_plan(),sort_keys=True,indent=2)+'\n').encode())
        print('new synthetic protocol',pin(make_plan()))
    elif sys.argv[1:]==['exercise']:
        out=BASE/'synthetic'
        out.mkdir(exist_ok=False)
        data=check(out)
        (out/'results.json').write_bytes((json.dumps(data,indent=2,sort_keys=True)+'\n').encode())
        print('checked',data['same_ordered_outputs'],data['recipient_claims'],data['cap']['distinct_checked_positions'])
    else:raise SystemExit('expected freeze or exercise')

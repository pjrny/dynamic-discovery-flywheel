"""Independent role-forecast assessments. Only precommitted binary development examples.
This log is separate from the scientific ledger. A source hash cannot establish review authority.
"""
from fractions import Fraction
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json,sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from engine.contract import pin, valid, need

FIELDS=set('registry governance rubric architecture method evaluator controls profile taxonomy assumptions axioms model runtime information_set endpoint role rules budget'.split())
STATES={'answered','abstained','timeout','model_throttle','ssd_throttle','invalid','control_failure'}
def exact(x,fields):
    need(type(x) is dict and set(x)==set(fields.split()),'schema')
def commit(path,obj):
    b=(json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    with path.open('xb') as f:
        f.write(b);f.flush();os.fsync(f.fileno())
    return sha256(b).hexdigest()
def read(path,h):
    b=path.read_bytes()
    need(sha256(b).hexdigest()==h,'digest')
    def unique(rows):
        need(len(dict(rows))==len(rows),'duplicate key')
        return dict(rows)
    return json.loads(b,object_pairs_hook=unique)

def plan(context,base,candidate,actors,examples,precommit,kind):
    need(type(context) is dict and set(context)==FIELDS and all(valid(x) for x in context.values()),'context')
    need(type(actors) is dict and set(actors)=={'proposer','labeler','auditor'} and len(set(actors.values()))==3 and
         all(valid(x) for x in actors.values()),'separate reviewers')
    need(valid(base) and valid(candidate) and base!=candidate and valid(precommit),'one prompt change')
    need(kind in ('development','synthetic'),'no native, held or live examples')
    need(type(examples) is list and 1<=len(examples)<=10000,'size')
    for x in examples:
        exact(x,'handle dependency split')
        need(valid(x['handle']) and valid(x['dependency']) and x['split'] in ('calibration','confirmation'),'example')
    need({v['split'] for v in examples}=={'calibration','confirmation'},'split missing')
    for field in ['dependency','handle']:
        need(len({v[field] for v in examples})==len(examples),'shared dependency or duplicate')
    return dict(schema='role-study/1',context=context,baseline=base,proposal=candidate,actors=actors,
                examples=examples,label_commitment=precommit,kind=kind,
                objective='paired binary prediction error, Brier score, abstentions, control failures and charged time',
                authority='review only',missing='exclude from paired quality; include operational counts')

def records(p,arm,rows):
    need(arm in ('baseline','proposal') and type(rows) is list,'arm')
    need([x['handle'] for x in p['examples']]==[x['handle'] for x in rows],'coverage')
    for v in rows:
        exact(v,'handle prompt answer confidence_bp status verified exposed ms')
        need(v['prompt']==p[arm] and type(v['ms']) is int and 0<=v['ms']<2**53,'version or charge')
        need(v['status'] in STATES and type(v['verified']) is bool and type(v['exposed']) is bool,'state')
        if v['status']=='answered':
            need(type(v['answer']) is bool and type(v['confidence_bp']) is int and
                 0<=v['confidence_bp']<=10000 and v['answer']==(v['confidence_bp']>=5000),'binary forecast')
        else:
            need(v['answer'] is None and v['confidence_bp'] is None,'imputed forecast')
            if v['status']=='control_failure':need(not v['verified'],'contradictory verification')
    return dict(registration=pin(p),arm=arm,rows=rows)

def evaluate(p,left,right,labels,reviewed):
    need(type(reviewed) in (set,frozenset) and all(valid(h) for h in reviewed) and
         {pin(p),pin(left),pin(right),pin(labels)}<=reviewed,'missing reviewed commitment')
    need(p==plan(p['context'],p['baseline'],p['proposal'],p['actors'],p['examples'],p['label_commitment'],p['kind']),'plan drift')
    for v,role in [(left,'baseline'),(right,'proposal')]:
        need(pin(records(p,role,v['rows']))==pin(v),'record drift')
    exact(labels,'owner reviewer entries')
    need(pin(labels)==p['label_commitment'] and labels['owner']==p['actors']['labeler']
        and labels['reviewer']==p['actors']['auditor'],'labels not independent')
    need([v['handle'] for v in labels['entries']]==[v['handle'] for v in p['examples']],'label population')
    summary={}
    for split in ('calibration','confirmation'):
        costs=[0,0];correct=[0,0];brier=[Fraction(0),Fraction(0)]
        statuses=[Counter(),Counter()];reasons=Counter();paired=0;changed=Counter()
        for e,a,b,l in zip(p['examples'],left['rows'],right['rows'],labels['entries'],strict=True):
            if e['split']!=split:continue
            exact(l,'handle truth check')
            need(all(type(l[k]) is bool for k in ('truth','check')),'label type')
            for j,v in enumerate((a,b)):
                statuses[j][v['status']]+=1;costs[j]+=v['ms']
            if l['truth']!=l['check']:reasons['label_disagreement']+=1
            elif a['exposed'] or b['exposed']:reasons['exposed']+=1
            elif not a['verified'] or not b['verified']:reasons['control_or_verification']+=1
            elif a['status']!='answered' or b['status']!='answered':reasons['incomplete']+=1
            else:
                paired+=1
                for j,v in enumerate((a,b)):
                    correct[j]+=int(v['answer']==l['truth'])
                    brier[j]+=(Fraction(v['confidence_bp'],10000)-int(l['truth']))**2
                if a['answer']!=b['answer']:changed['loss' if a['answer']==l['truth'] else 'gain']+=1
                else:changed['tie']+=1
        summary[split]=dict(paired=paired,excluded=reasons,states=statuses,attempt_ms=costs,changes=changed,
             error_rate=[float(1-Fraction(n,paired)) if paired else None for n in correct],
             brier=[float(v/paired) if paired else None for v in brier])
    return dict(schema='separate-skill-log/1',kind=p['kind'],study=pin(p),records=[pin(left),pin(right)],labels=pin(labels),
                assessment=summary,prompt_change=False,admissions=0,scientific_q=None)

def fixture():
    c={k:pin(['synthetic',k]) for k in FIELDS}
    actors={k:pin(['role',k]) for k in ['proposer','labeler','auditor']}
    cases=[dict(handle=pin(['dev',i]),dependency=pin(['dep',i]),split='calibration' if i<5 else 'confirmation') for i in range(12)]
    labels=dict(owner=actors['labeler'],reviewer=actors['auditor'],entries=[
        dict(handle=e['handle'],truth=bool(i%2),check=not bool(i%2) if i==11 else bool(i%2)) for i,e in enumerate(cases)])
    p=plan(c,pin('prompt-1'),pin('prompt-2'),actors,cases,pin(labels),'synthetic')
    arms=[]
    for j,arm in enumerate(('baseline','proposal')):
        rows=[]
        for i,e in enumerate(cases):
            status={2:'abstained',7:'timeout',8:'control_failure'}.get(i,'answered') if j else 'answered'
            predicted=bool(i%2) ^ (i in ({0,1,5} if not j else {6,9}))
            ok=status=='answered'
            rows.append(dict(handle=e['handle'],prompt=p[arm],answer=predicted if ok else None,
                confidence_bp=(8000 if predicted else 2000) if ok else None,status=status,
                verified=status!='control_failure',exposed=i==10,ms=2+j))
        arms.append(records(p,arm,rows))
    return p,*arms,labels

if __name__=='__main__':
    p,l,r,y=fixture()
    # These scripted forecasts are a format and arithmetic check only. No model was run.
    result=evaluate(p,l,r,y,{pin(x) for x in (p,l,r,y)})
    print(json.dumps(result,sort_keys=True,indent=2))

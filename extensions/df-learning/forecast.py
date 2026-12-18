"""Historical grade-forecast diagnostics. All loss and selection tests use exact fractions."""
from fractions import Fraction as F
from collections import Counter
from hashlib import sha256
import json

TIERS={'A':(40,35,30,25),'B':(30,25,20,15),'C':(15,15,15,15)}
PERIODS=('EC1','QS','CD-SDP1')
GRADES=(F(0),F(1,4),F(1,2),F(4,5),F(1))
SPECIAL=('NOT-RUN','STATEMENT-MISMATCH')


def need(ok,label):
    if not ok:raise ValueError(label)


def number(x):
    need(type(x) in (float,int) and 0<=x<=1,'invalid grade or prior')
    return F(str(x))


def mean(v):
    need(len(v)>0,'no observations')
    return sum(v,F(0))/len(v)


def prior(v):
    need(v['tier'] in TIERS and v['difficulty'] in ('D1','D2','D3','D4'),'unknown stratum')
    return F(TIERS[v['tier']][int(v['difficulty'][1])-1],100)


def errors(pred,q):
    need(len(pred)==len(q)>0,'missing pairs')
    return [(x-y)**2 for x,y in zip(pred,q,strict=True)]


def calibration(pred,q):
    loss=mean(errors(pred,q))
    period=mean(q)
    ref=mean(errors([period]*len(q),q))
    bias=mean(pred)-period
    return dict(n=len(q),prior=float(mean(pred)),realized=float(period),error_signed=float(bias),
                brier=float(loss),period_loss=float(ref),skill=float(1-loss/ref) if ref else None,
                action='variance_unidentifiable' if not ref else
                'review_prior' if loss>=ref else 'no_prior_flag')


def separate(roster,train,check):
    # During fitting the comparison side includes metadata only, never a future result.
    need(len(train)==67 and len(check)==349 and len(roster)==600,'membership')
    need(len(set(t['entry'] for t in train) | set(check))==416,'repeat or dependency')
    need(set(check)<=roster.keys() and {t['entry'] for t in train}<=roster.keys(),'unknown id')
    for t in train:
        need(t['gate']=='G0' and t['date']=='2026-12-08' and t['batch'].startswith(('EA-','EB-'))
             and t['reading']=='FLAT' and number(t['q']) in GRADES
             and number(t['prior_mean'])==prior(roster[t['entry']]),'fit mismatch')
    observed=mean([number(t['q']) for t in train])
    shift=observed-mean([prior(roster[t['entry']]) for t in train])
    target={}
    for i in check:
        x=prior(roster[i])
        target[i]=(x,max(F(0),min(F(1),x+shift)),observed)
    return shift,target


def paired(rows,name):
    def losses(k):return [r[k] for r in rows]
    p=mean(losses('base_loss'))
    a=mean(losses('shift_loss'))
    c=mean(losses('constant_loss'))
    y=[t['q'] for t in rows]
    ref=mean(errors([mean(y)]*len(y),y))
    up=sum(t['shift_loss']<t['base_loss'] for t in rows)
    down=sum(t['shift_loss']>t['base_loss'] for t in rows)
    return dict(scope=name,n=len(rows),base=float(p),shifted=float(a),past_mean=float(c),
                delta_vs_base=float(a-p),delta_vs_past_mean=float(a-c),improved=up,worsened=down,
                tied=len(rows)-up-down,beats_both=a<min(p,c),period_loss=float(ref),
                shifted_skill=float(1-a/ref) if ref else None,
                calibration_veto=not ref or a>=ref)


def analyze(pool,clusters,events):
    roster={v['id']:v for v in pool}
    families={v['id']:v['family'] for v in clusters}
    need(len(roster)==len(pool)==len(clusters)==600 and roster.keys()==families.keys(),'cohort')
    need(len(events)==422,'reading count')
    train,qs,deep=events[:67],events[67:416],events[416:]
    shift,pred=separate(roster,train,[r['entry'] for r in qs])
    need(all(row['batch'].startswith('QS-') and row['gate']=='G0' and row['date']=='2026-12-09'
             and row['reading'] in ('FLAT',*SPECIAL) for row in qs),'second group')
    need(len({e['entry'] for e in deep})==6 and all(e['entry'] in pred and e['gate']=='G1'
             and e['batch']=='CD-SDP1' and e['date']=='2026-12-09' for e in deep),'deep group')
    need(all(number(r['q']) in GRADES and number(r['prior_mean'])==prior(roster[r['entry']])
             for r in events),'changed static forecast')
    periods=[]
    for label,block in zip(PERIODS,[train,qs,deep],strict=True):
        periods.append(dict(period=label,**calibration([number(r['prior_mean']) for r in block],
                  [number(r['q']) for r in block])))
    details=[]
    for n,row in enumerate(qs,68):
        k=row['entry']
        p,a,c=pred[k]
        y=number(row['q'])
        details.append(dict(line=n,id=k,family=families[k],harvest='second' if k.isdecimal() else 'first',
            batch=row['batch'],reading=row['reading'],q=y,base=p,shifted=a,past_mean=c,
            base_loss=(p-y)**2,shift_loss=(a-y)**2,constant_loss=(c-y)**2))
    selected=[x for x in details if x['reading']=='FLAT']
    need(len(selected)==342 and Counter(x['reading'] for x in details if x not in selected)==
        {'NOT-RUN':6,'STATEMENT-MISMATCH':1},'missingness')
    views=[paired(details,'QS / all recorded grades'),paired(selected,'QS / FLAT only')]
    for field in ('family','harvest'):
        for label in sorted({r[field] for r in details}):
            views.append(paired([r for r in details if r[field]==label],field+' / '+label))
    exact={i:[str(n) for n in ns] for i,ns in pred.items()}
    loss_sums={k:str(sum(r[k] for r in details)) for k in ('base_loss','shift_loss','constant_loss')}
    return dict(periods=periods,diagnostics=views,rows=[{k:str(v) if isinstance(v,F) else v for k,v in r.items()}
                for r in details],shift=str(shift),shift_decimal=float(shift),
                prediction_digest=sha256(json.dumps(exact,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                total_squared_errors=loss_sums,
                meets_screen=all(r['beats_both'] for r in views[:2]),
                eligible_for_promotion=False,live_actions=0,scientific_grade=None,
                scope='Historical forecasting of deliverable grades only')


def tests(pool,clusters,events):
    from copy import deepcopy
    baseline=analyze(pool,clusters,events)
    bad=0
    for index,key,value in [(0,'q',True),(2,'q',None),(14,'gate','G1'),(63,'batch','QS-1'),
                            (67,'entry',events[0]['entry']),(80,'q',0.7),(81,'reading','unknown'),
                            (100,'prior_mean',0),(300,'date','2026-12-08'),(421,'gate','G0'),
                            (421,'entry',events[0]['entry'])]:
        data=deepcopy(events)
        data[index][key]=value
        try:analyze(pool,clusters,data)
        except ValueError:bad+=1
        else:raise AssertionError('accepted changed membership or label')
    need(calibration([F(1,4)],[F(1,2)])['skill'] is None,'zero variance')
    data=deepcopy(events)
    for e in data[67:416]:e['q']=0 if e['q'] else 0.5
    altered=analyze(pool,clusters,data)
    need(altered['prediction_digest']==baseline['prediction_digest'] and
         altered['total_squared_errors']!=baseline['total_squared_errors'],'future labels affect predictions')
    return dict(rejected=bad,zero_variance_undefined=True,later_label_flips=349,predictions_unchanged=True)

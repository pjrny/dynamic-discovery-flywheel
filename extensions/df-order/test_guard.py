"""Generated development cases only. No real statement, result, blind input or job."""
import sys
from copy import deepcopy
from pathlib import Path
import json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import order_guard as g
sys.path.pop(0)
if g.CODE != '2e5632b68e098ef28a520e945386d2c2e255b43429c491bc4559686c42094fea':
    raise ValueError('software version')
from order_guard import pin, require


def fixture(n=30,family='SIEVE',mode='ordinary'):
    order=[{k:pin(['fictional',k,i]) for k in ('case','unit','statement')} for i in range(n)]
    common={k:pin(['demo',k]) for k in g.WORK if k not in ('statement','seed')}
    common.update(pool=pin(order),family=pin(family),stage=pin('synthetic'),
                  visibility=pin('development-only'),evidence=pin('fixture'))
    p=dict(schema=g.SCHEMA,software=g.CODE,release=g.RELEASE_ID,cycle=pin('synthetic cycle'),
           family=family,mode=mode,rule=pin(['reported-conformance/1',g.MAP_PIN,family,mode]),
           common=common,ordered=order)
    return p


def evidence(p,prior):
    ctx=g.prepare(p,prior)
    rows=[]
    for i,x in enumerate(p['ordered']):
        r={key:pin([prior,key,i]) for key in ('event','artifact','checker','evidence')}
        rows.append(dict(r,case=x['case'],unit=x['unit'],context=ctx[x['case']],
                         registration=prior,controls=p['common']['controls'],control_ok=True,
                         status='checked',tag='sampled' if p['family']=='SIM' else ('sampled','bound','sieve')[i%3],conforms=True))
    return rows


def no_reading(row):
    row.update(control_ok=None,artifact=None,checker=None,status='unscored',
               tag=None,conforms=None)


def result(p,x):
    r=g.review(p,pin(p),x,g.snapshot(x))
    require(r['new_grade'] is None and all(r[k] is False for k in ('activate','dispatch','allow_reduced_check')),
            'authority leak')
    return r


def tests():
    labels=[]
    def passed(label):
        require(label not in labels,'duplicate test')
        labels.append(label)
    def reject(label,fn):
        try:
            fn()
        except ValueError:
            passed('reject '+label)
        else:
            raise AssertionError(label)
    def yes(label,ok):
        require(ok,label)
        passed('check '+label)

    p=fixture()
    prior=pin(p)
    x=evidence(p,prior)
    first=result(p,x)
    yes('ordinary includes sampled',first['eligible']==30 and first['selected_digest']==pin([r['event'] for r in x[:10]]))
    y=list(reversed(x))
    yes('arrival order cannot select cases',result(p,y)['selected_digest']==first['selected_digest'])
    reject('reordered snapshot with old head',lambda:g.review(p,prior,y,g.snapshot(x)))
    reject('no prior',lambda:g.review(p,None,x,g.snapshot(x)))
    reject('no head',lambda:g.review(p,prior,x,None))
    for name in g.PARTS:
        reject('release '+name,lambda:g.binding(dict(g.PARTS,**{name:pin(['stale',name])}),
                                                   {g.RELEASE_ID:'tested'}))
    for name in p['common']:
        stale=deepcopy(p)
        stale['common'][name]=pin(['different',name])
        reject('plan '+name,lambda:g.prepare(stale,prior))
    for name in ('release','software','cycle','rule'):
        stale=deepcopy(p)
        stale[name]=pin('different revision')
        reject('stale '+name,lambda:g.prepare(stale,prior))
    for f in ('DESK','GRAPHON','DP','OTHER','SDP','TDA','QEC','UNKNOWN'):
        plan=fixture(family=f)
        reject('unsupported '+f,lambda:g.prepare(plan,pin(plan)))
    for n in (0,10,29,601):
        plan=fixture(n)
        reject('size '+str(n),lambda:g.prepare(plan,pin(plan)))
    for field in ('case','unit','statement'):
        plan=deepcopy(p)
        plan['ordered'][-1][field]=plan['ordered'][0][field]
        plan['common']['pool']=pin(plan['ordered'])
        reject('alias '+field,lambda:g.prepare(plan,pin(plan)))
    for swap in (1,10,29):
        plan=deepcopy(p)
        slots=plan['ordered']
        slots[0],slots[swap]=slots[swap],slots[0]
        plan['common']['pool']=pin(slots)
        reject('permuted order '+str(swap),lambda:g.prepare(plan,prior))
        reject('new registration with old receipts '+str(swap),lambda:result(plan,x))
    for f in x[0]:
        y=deepcopy(x)
        del y[-1][f]
        reject('omitted '+f,lambda:result(p,y))
    for f in ('case','unit','context','event','artifact','checker','evidence'):
        y=deepcopy(x)
        y[-1][f]=y[0][f]
        reject('reused '+f,lambda:result(p,y))
    for f,v in [('tag','unknown'),('tag',None),('conforms',1),('control_ok',1),('control_ok',None),
                ('control_ok',False),('controls',pin('changed')),('registration',pin('lost')),
                ('stage','G0'),('outcome','FLAT'),('grade',0),('identity','author')]:
        y=deepcopy(x)
        y[0][f]=v
        reject(f+' '+str(v),lambda:result(p,y))
    for status in ('withdrawn','failed_control','budget_stop','timeout','unread','retracted','appealed'):
        y=deepcopy(x)
        y[-1]['status']=status
        reject(status,lambda:result(p,y))
    for n in (1,10,20,29):
        reject('partial '+str(n),lambda:result(p,x[:n]))
    y=deepcopy(x)
    no_reading(y[0])
    yes('unscored separate',result(p,y)['selected_digest']==pin([r['event'] for r in x[1:11]]))
    for f,v in [('conforms',False),('tag','sampled'),('artifact',pin('leak')),('control_ok',True)]:
        mutated=deepcopy(y)
        mutated[0][f]=v
        reject('unscored with '+f,lambda:result(p,mutated))
    for j in range(10):
        y=deepcopy(x)
        y[j]['conforms']=False
        r=result(p,y)
        yes('no selection past exception '+str(j),r['state']=='inconsistent' and r['observed']==10
            and r['violations_in_prefix']==1 and r['selected_digest']==first['selected_digest'])
    y=deepcopy(x)
    y[10]['conforms']=False
    yes('retain later exception',result(p,y)['state']=='later_exception')
    y=deepcopy(x)
    for row in y[9:]:
        no_reading(row)
    r=result(p,y)
    yes('nine insufficient',r['state']=='insufficient' and r['observed']==9 and r['excluded']['unscored']==21)
    ex=fixture(mode='exhaustive')
    rows=evidence(ex,pin(ex))
    r=result(ex,rows)
    mask=[j for j in range(30) if j%3]
    yes('exclude sampled exactly',r['excluded']['sampled']==10 and r['eligible']==20 and
        r['selected_digest']==pin([rows[i]['event'] for i in mask[:10]]))
    for row in rows:
        row['tag']='sampled'
    yes('all sampled is insufficient',result(ex,rows)['state']=='insufficient')
    reject('mixed predicate',lambda:result(ex,x))
    sim=fixture(family='SIM',mode='exhaustive')
    srows=evidence(sim,pin(sim))
    status=result(sim,srows)
    yes('permanent SIM sample',status['excluded']['sampled']==30 and status['eligible']==0
        and status['state']=='insufficient')
    for tag in ('bound','sieve'):
        bad=deepcopy(srows)
        bad[-1]['tag']=tag
        reject('SIM '+tag,lambda:result(sim,bad))
    stress=[]
    for f in sorted(g.FAMILIES):
        for mode in ('ordinary','exhaustive'):
            s=fixture(60,f,mode)
            events=evidence(s,pin(s))
            r=result(s,events)
            expected=60 if mode=='ordinary' else (0 if f=='SIM' else 40)
            yes('fixture '+f+' '+mode,r['state']==('review_only' if expected else 'insufficient') and
                r['eligible']==expected)
            stress.append(dict(family=f,mode=mode,generated=len(events),receipt=r))
    s=fixture(600)
    rows=evidence(s,pin(s))
    r=result(s,rows)
    yes('600 generated slots',r['observed']==10 and r['eligible']==600)
    rows[-1]['evidence']=rows[0]['evidence']
    reject('late reuse in 600',lambda:result(s,rows))

    yes('bound release',g.RELEASE_ID == g.binding(g.PARTS,{g.RELEASE_ID:'tested'}))
    reject('unverified release', lambda:g.binding(g.PARTS, {g.RELEASE_ID:'unverified'}))
    for field,value in [('schema','ordered-review/unknown'),
                        ('rule',pin(['reported-conformance/1',pin('other map'),p['family'],p['mode']]))]:
        wrong=deepcopy(p)
        wrong[field]=value
        reject('reissued '+field, lambda:g.prepare(wrong,pin(wrong)))
    require(len(labels)>=136 and len(labels)==len(set(labels)), 'incomplete test set')
    return dict(kind='generated', passed=len(labels), admissions=0, scientific_q=None,
                schema=g.SCHEMA, package=g.PACKAGE, code=g.CODE, release=g.RELEASE_ID,
                components=g.PARTS, native_map=g.MAP_PIN, source=g.SOURCE,
                versions=dict(package=g.PACKAGE, schema=g.SCHEMA, framework=g.EDITION,
                              native=g.NATIVE, release=g.RELEASE_ID, components=g.PARTS,
                              native_map=g.MAP_PIN, parent_lab=g.PARENT_LAB))


if __name__ == '__main__':
    require(len(sys.argv) == 1, 'no arguments')
    print(json.dumps(tests(), sort_keys=True, allow_nan=False))

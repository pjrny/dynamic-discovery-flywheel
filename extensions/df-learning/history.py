"""Read a verified original snapshot and reconstruct its historical learning diagnostics offline."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json, sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import beliefs, operations, forecast

LOCK='2339f4cac6bbe9eb88e2100758b7d6913742cf34543bbecebcdf10276a338258'
PREFIXES=('NTX','CBX','GTX','TPX','AGX','CSX')
# Documentary duplicate labels only. No claim of mathematical equivalence.
DROPS={'GTX-25':'FIN-08','GTX-37':'FIN-20','GTX-45':'CBX-03',
       'AGX-01':'TPX-21','CBX-34':'TPX-48','CBX-39':'CSX-28'}
def sha(b):return sha256(b).hexdigest()
def need(ok,label):
    if not ok:raise ValueError(label)


def contract():
    raw=(D/'original.json').read_bytes()
    need(sha(raw)==LOCK,'unknown edition')
    return json.loads(raw)


def read(root):
    root=Path(root).resolve(strict=True)
    files={}
    for name,digest in contract()['files'].items():
        path=root/name
        need(path.is_file() and path.resolve()==path and path.stat().st_size<=4000000,'source path or size')
        raw=path.read_bytes()
        if sha(raw)!=digest:raw=raw.replace(b'\r\n',b'\n')
        need(sha(raw)==digest,'wrong source')
        files[name]=raw
    return files


def unique(rows,key):
    out={v[key]:v for v in rows}
    need(len(rows)==len(out),'repeated identity')
    return out


def records(files,p):
    return [json.loads(x) for x in files[p].splitlines()]


def body_hash(row):
    body={k:v for k,v in row.items() if k!='id'}
    return sha(json.dumps(body,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())


def provenance(files,pool):
    def origin(row,path,line):
        return dict(origin_id=row['id'],path=path,line=line,content=body_hash(row),
                    topup=path.endswith('-topup.jsonl'))
    sources=[origin(row,k,i) for k in sorted(files) if k.startswith('pool/expansion/')
             for i,row in enumerate(records(files,k),1)]
    raw=unique(sources,'origin_id')
    selected=unique(sources,'content')
    need(len(sources)==306,'harvest coverage')
    out,by_origin={},{}
    for n,v in enumerate(pool,1):
        key=v['id']
        if n<=300:
            need(not key.isdecimal(),'unexpected order')
            out[key]=origin(v,'pool/pool.jsonl',n)
            continue
        need(key==str(n),'numeric sequence')
        row=selected.get(body_hash(v))
        need(row and row['origin_id'].split('-')[0]==PREFIXES[(n-301)//50],'no exact content match')
        by_origin[row['origin_id']]=key
        out[key]=row
    need(set(raw)-set(by_origin)==set(DROPS) and len(out)==600,'harvest remainder')
    need(sum(r['topup'] for r in out.values())==6,'top-up count')
    dropped=[]
    for key,retained in DROPS.items():
        official=by_origin.get(retained,retained)
        need(official in out and out[official]['origin_id']==retained,'dangling documentary link')
        dropped.append(dict(**raw[key],retained_origin=retained,retained_id=official,
                   basis='pool/README.md lines 16-19',transfer=False))
    return out,dropped


def evidence(files):
    ver,events={},{}
    for k in sorted(files):
        if not k.startswith('pool/qs-results/') or not k.endswith('.jsonl'):continue
        dest=ver if k.endswith('-verdicts.jsonl') else events
        for line,row in enumerate(records(files,k),1):
            need(row['entry'] not in dest,'multiple sweep rows')
            dest[row['entry']]=(k,line,row)
    need(len(ver)==600 and len(events)==349,'sweep membership')
    return ver,events


def collect(files):
    cfg=contract()
    need(set(files)==set(cfg['files']) and all(type(v) is bytes and sha(v)==cfg['files'][k]
         for k,v in files.items()),'input substitution')
    pool=records(files,'pool/pool.jsonl')
    clusters=records(files,'pool/clusters.jsonl')
    ev=records(files,'pool/results.jsonl')
    origin,dropped=provenance(files,pool)
    native=beliefs.collect(files)
    ops=operations.collect(files)
    study=forecast.analyze(pool,clusters,ev)
    ver,events=evidence(files)
    gates=unique([v for v in ops['gate_rows'] if v['pool_line'] is not None and v['pool_line']!=''],'pool_line')
    need(len(gates)==73 and not set(range(68,417)).intersection(gates),'declared posture coverage')
    cases=[]
    primary=unique([r for r in native['events'] if r['gate']=='G0'],'id')
    secondary=unique([r for r in native['events'] if r['gate']=='G1'],'id')
    for j,t in enumerate(native['entries'],1):
        i=t['id']
        path,k,decision=ver[i]
        first=primary.get(i)
        other=secondary.get(i)
        reading=first['reading'] if first else None
        origin_row=origin[i]
        if i in events:
            need(first and events[i][2]==ev[first['line']-1],'changed fragment')
        if i.isdecimal():
            need(t['area_slice']==beliefs.AREAS[PREFIXES.index(origin_row['origin_id'].split('-')[0])],
                 'area crosswalk')
        cases.append(dict(**t,pool_line=j,origin=origin_row['origin_id'],origin_path=origin_row['path'],
             origin_line=origin_row['line'],content_pin=origin_row['content'],topup=origin_row['topup'],
             native_verdict=decision['verdict'],verdict_path=path,verdict_line=k,verdict_q=decision.get('q'),
             first_line=first['line'] if first else None,first_q=first['recorded_q'] if first else None,
             second_line=other['line'] if other else None,second_q=other['recorded_q'] if other else None,
             first_reading=reading,recorded_event=bool(first),
             recorded_flat=reading=='FLAT' if reading=='FLAT' else None,
             grade_observation='no_event' if not first else 'recorded_grade' if reading=='FLAT' else 'held_'+reading,
             first_gate_ledger_line=gates.get(first['line'],{}).get('gate_line') if first else None,
             secondary_gate_ledger_line=gates.get(other['line'],{}).get('gate_line') if other else None,
             decision_use=False,new_grade=None,discovery_forecast=None))
    need(len([t for t in cases if t['first_gate_ledger_line']])==67,'gate binding')
    for r in native['events']:
        source=ev[r['line']-1]
        r['source_hash']=sha(files['pool/results.jsonl'].splitlines()[r['line']-1])
        r['correction_present']='correction' in source
        r['recorded_posture']=source['posture']
        r['artifact']=source['artefact']
        if r['id'] in events and r['gate']=='G0':
            r['sweep_source'],r['sweep_line']=events[r['id']][:2]
        else:r['sweep_source']=r['sweep_line']=None
        r['grade_use']='historical_only'
        r['predictor_credit']=None
        r['observation']=r['reading'] if r['reading']=='FLAT' else None
        r['base_prior_at_intake']=True
        r['event_ledger_line']=gates.get(r['line'],{}).get('gate_line')
    n=Counter(c['grade_observation'] for c in cases)
    need(n=={'no_event':184,'recorded_grade':409,'held_NOT-RUN':6,'held_STATEMENT-MISMATCH':1},'coverage')
    decisions=Counter(t['native_verdict'] for t in cases)
    need(sum(decisions.values())==600 and decisions['KILL']==33,'retirement vocabulary')
    actual=Counter(r['reading'] for r in native['events'])
    need(actual=={'FLAT':415,'NOT-RUN':6,'STATEMENT-MISMATCH':1},'unexpected reading')
    return dict(summary=dict(source=cfg['commit'],schema='original-learning-report/1',inputs=LOCK,
        ids=len(cases),top_ups=len(dropped),harvest_records=306,quick_sweep_fragment_matches=len(events),
        recorded_observations=dict(n),verdict_counts=dict(decisions),
        retirement_share=decisions['KILL']/len(cases),retirement_value=None,
        native=native['summary'],periods=study['periods'],operations=ops['summary'],
        alternative={k:v for k,v in study.items() if k not in ('rows','periods')},
        discovery=dict(population='recorded FLAT readings only',observations=actual['FLAT'],
            nonflat_observed=actual['NON-FLAT'],prior=None,skill=None,reason='no outcome variance, no separate prediction ledger'),
        holds=['prior-driven allocation veto','detector coverage incomplete','no independent validation',
               'no case-level credit or blame','no inference from absent or non-run grades'],
        changes=dict(queue=0,scores=0,assumptions=0,registry=0,posture=0,external_calls=0)),
        cases=cases,observations=native['events'],slices=native['slices'],queue=native['queue'],
        gates=ops['gate_rows'],forecasts=study['rows'],omissions=dropped,tests=native['tests'])


def tests(files):
    value=collect(files)
    mutations=0
    for k in files:
        try:collect({**files,k:files[k]+b' '})
        except ValueError:mutations+=1
        else:raise AssertionError(k)
    need(mutations==len(files)==58,'uncovered pins')
    pool,clusters,ev=[records(files,'pool/'+k+'.jsonl') for k in ('pool','clusters','results')]
    changed=pool.copy()
    changed[300]={**pool[300],'name':'changed'}
    try:provenance(files,changed)
    except ValueError:pass
    else:raise AssertionError('inferred mapping from order')
    return dict(mutated_inputs_rejected=mutations,position_only_rejected=True,
                projections=value['tests'],ledger=value['summary']['operations']['boundary_tests'],
                forecast=forecast.tests(pool,clusters,ev))


def main(args):
    need(len(args)==2 and args[0] in ('summary','cases','observations','forecasts','queue','slices',
          'omissions','gates','toml','check'),'use a known view and the local archive directory')
    name,root=args
    files=read(root)
    if name=='toml':
        sys.stdout.buffer.write(beliefs.projection(files))
        return
    obj=tests(files) if name=='check' else collect(files)[name]
    print(json.dumps(obj,sort_keys=True,ensure_ascii=True,allow_nan=False))


if __name__=='__main__':
    try:main(sys.argv[1:])
    except (ValueError,KeyError,TypeError,IndexError,OSError):
        print('{"status":"held"}')
        sys.exit(2)

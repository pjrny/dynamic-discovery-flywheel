"""Rebuild and verify the public historical tables. Reads local data only."""
from collections import Counter, defaultdict
import csv, hashlib, io, json, re, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import source_verify

ROOT='ea91f118396c79199bc4e954ff6f593dbc3d37f8'
LOCK='2339f4cac6bbe9eb88e2100758b7d6913742cf34543bbecebcdf10276a338258'
NAMES=('pool/pool.jsonl','pool/results.jsonl','pool/clusters.jsonl')
GOV='docs/governance-v2-enacted.md'
RUBRIC='docs/risk-reward-layer.md'
FIELDS=('date','batch','gate','reading','q','w','prior_mean','posture','artefact')

def need(v,msg):
    if not v:raise ValueError(msg)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def encode(d):
    return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def lock(data):
    need(sha(data)==LOCK,'input manifest')
    o=json.loads(data)
    need(o['commit']==ROOT and len(o['files'])==58,'edition')
    return o

def read_source(root,cfg):
    root=root.resolve(strict=True)
    out={}
    for name,pin in cfg['files'].items():
        p=root/name
        need(p.resolve()==p and p.is_file() and p.stat().st_size<4000000,'archive member')
        data=p.read_bytes()
        if sha(data)!=pin:data=data.replace(b'\r\n',b'\n')
        need(sha(data)==pin,'changed archive')
        out[name]=data
    return out

def cell(v):
    if v is None:return ''
    s=str(v)
    need(s.isascii() and s.isprintable() and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_./?-]*',s)
         and '..' not in s and len(s)<=180,'unsafe cell')
    return s

def table(rows):
    need(bool(rows),'empty table')
    cols=list(rows[0])
    lines=['\t'.join(cols)]
    for row in rows:
        need(list(row)==cols,'row schema')
        lines.append('\t'.join(cell(row[k]) for k in cols))
    return ('\n'.join(lines)+'\n').encode('ascii')

def parse(data):
    return list(csv.DictReader(io.StringIO(data.decode('ascii')),delimiter='\t'))

def records(files,path):
    return [(n,json.loads(raw),sha(raw)) for n,raw in enumerate(files[path].splitlines(),1)]

def histogram(rows,key):
    return dict(Counter(r[key] for r in rows))

def make(files,manifest):
    cfg=lock(manifest)
    need(cfg['files']=={n:sha(v) for n,v in files.items()},'changed member')
    pool,results,clusters=NAMES
    by_id=defaultdict(list)
    decisions={}
    for p in sorted(files):
        if p.startswith('pool/qs-results/') and p.endswith('-verdicts.jsonl'):
            for n,r,h in records(files,p):
                i=r['entry']
                need(i not in decisions,'duplicate verdict')
                decisions[i]=dict(native_verdict=r['verdict'],verdict_q=r['q'],verdict_path=p,
                                  verdict_line=n,verdict_sha256=h)
    ev=[]
    for n,r,h in records(files,results):
        i=r['entry']
        by_id[i].append(n)
        ev.append(dict(id=i,line=n,**{k:r[k] for k in FIELDS},
                   correction='correction' in r,source_sha256=h))
    classification={r['id']:(r,n,h) for n,r,h in records(files,clusters)}
    cases=[]
    for n,r,h in records(files,pool):
        i=r['id']
        cl,m,ch=classification[i]
        seq=by_id.get(i,[])
        cases.append(dict(id=i,pool_line=n,family=cl['family'],tier=r['tier'],difficulty=r['difficulty'],
                     evaluator_status=cl['evaluator_status'],**decisions[i],first_line=seq[0] if seq else None,
                     second_line=seq[1] if len(seq)==2 else None,events=len(seq),
                     first_reading=ev[seq[0]-1]['reading'] if seq else None,
                     source_sha256=h,cluster_line=m,cluster_sha256=ch))
    t={'cases.tsv':table(cases),'events.tsv':table(ev)}
    counts=source_verify.verify(files,parse(t['cases.tsv']),parse(t['events.tsv']))
    nb=[]
    seen={}
    for j in range(1,6):
        p=f'state/nb-fragments/nb{j}-results.jsonl'
        seen[j]=set()
        for n,r,h in records(files,p):
            i=r['entry']
            need(i not in seen[j] and r['batch']=='NB-'+str(j),'duplicate or wrong fragment')
            seen[j].add(i)
            nb.append(dict(id=i,source_path=p,line=n,**{k:r[k] for k in FIELDS},
                      arm=r.get('arm'),agree=r.get('agree'),escalated=r.get('escalated'),
                      roster_id_match=i in classification,source_sha256=h))
    t['fragments.tsv']=table(nb)
    groups=[]
    for family in sorted(set(r['family'] for r in cases)):
        c=[r for r in cases if r['family']==family]
        readings=Counter(r['first_reading'] for r in c)
        groups.append(dict(family=family,cases=len(c),no_gate=readings[None],
                      first_flat=readings['FLAT'],first_not_run=readings['NOT-RUN'],
                      first_statement_mismatch=readings['STATEMENT-MISMATCH'],
                      followup=sum(r['events']==2 for r in c),gate_rows=sum(r['events'] for r in c),
                      verdict_blank_q=sum(r['verdict_q'] is None for r in c),
                      verdict_zero_q=sum(r['verdict_q']==0 for r in c),
                      continue_verdict=sum(r['native_verdict']=='CONTINUE' for r in c)))
    t['families.tsv']=table(groups)
    overlap=sorted(seen[1]&seen[2])
    need(len(groups)==12 and len(overlap)==10 and len(nb)==27 and sum(r['gate_rows'] for r in groups)==422,
         'group coverage')
    skip=[r['id'] for r in cases if r['events'] and r['verdict_q'] is None]
    summary=dict(schema='historical-ledger/1',edition=cfg['edition'],source_commit=ROOT,
        source_tree=cfg['tree'],source_manifest=LOCK,source_repository='pjrny/dynamic-discovery-flywheel',
        evidence='public historical snapshot',files_at_snapshot={p:cfg['files'][p] for p in
        (*NAMES,GOV,RUBRIC,'docs/meta-metric-spec.md','harness/pool_updater.py')},
        event_context={k:None for k in ['architecture','governance','scoring_rubric','registry','taxonomy',
                       'method_version','evaluator_version','controls','assumptions','axioms','runtime']},
        counts=counts,verdicts=histogram(cases,'native_verdict'),readings=histogram(ev,'reading'),
        stages=histogram(ev,'gate'),blank_verdict_q=sum(r['verdict_q'] is None for r in cases),
        zero_verdict_q=sum(r['verdict_q']==0 for r in cases),blank_verdict_with_prior_event=skip,
        q_zero_by_reading=histogram([r for r in ev if r['q']==0],'reading'),
        corrections=[r['line'] for r in ev if r['correction']],fragments=histogram(nb,'batch'),
        nb1_nb2_shared_ids=overlap,fragment_ids=len(set(r['id'] for r in nb)),
        fragment_ids_in_roster=len(set(r['id'] for r in nb if r['roster_id_match'])),
        fragments_counted_as_gate_events=0,independent_comparisons=0,new_grades=0,
        files={p:sha(b) for p,b in t.items()})
    t['snapshot.json']=encode(summary)
    return t

def run(root):
    raw=(HERE/'original.json').read_bytes()
    files=read_source(root,lock(raw))
    out=make(files,raw)
    for name,b in out.items():
        dst=HERE/name
        need(dst.resolve()==dst and dst.is_file() and dst.read_bytes()==b,'changed table')
    return {'verified':True,'source':ROOT,'tables':len(out),'counts':json.loads(out['snapshot.json'])['counts']}

if __name__=='__main__':
    try:
        need(len(sys.argv)==2,'give original root')
        print(json.dumps(run(Path(sys.argv[1])),sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,IndexError):
        print('{"verified":false}')
        sys.exit(2)

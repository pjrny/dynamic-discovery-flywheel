"""Inspect saved artifacts for one published snapshot. Never import archived programs."""
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
REV='ea91f118396c79199bc4e954ff6f593dbc3d37f8'
TREE='c4947176b76d5de9c18a905b09b9c565d89a74b3'
EDITION='fw-2026-12-09-r2'
HASH='fde04b019576305c01eb2da40e74acc25fff0b65d3ee7c263b6164b4bee6f4f0'
DATA='artifacts/datasets/'
EA=['ea1','ea2','ea3','eb1','eb2','eb3','eb4','eb5','eb6']
QS=['alg','enum-a','enum-b','opt','sdp','sieve','sim','small']
POLICY={'governance':'docs/governance-v2-enacted.md','rubric':'docs/risk-reward-layer.md',
        'architecture':'docs/phase2-design.md','families':'docs/cluster-map.md',
        'method_reference':'methods/README.md','exchange':'docs/ledger-exchange.md'}


def need(ok):
    if not ok:
        raise ValueError('unrecognized snapshot')


def digest(b):
    return sha256(b).hexdigest()


def wire(x):
    return (json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()


def table(rows):
    f=StringIO(newline='')
    w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n')
    w.writeheader()
    for x in rows:
        need(all(not str(v).lstrip().startswith(('=','+','-','@')) and not set(str(v)) & set('\t\r\n') for v in x.values()))
        w.writerow(x)
    return f.getvalue().encode()


def paths():
    files=set(POLICY.values())|{'pool/results.jsonl','pool/clusters.jsonl','pool/pool.jsonl',
        DATA+'ec_sieve.py',DATA+'ec_fin05_solver.py',DATA+'ec-fin05.json',DATA+'qs-sdp.json',
        'artifacts/cd-sdp1-first-clarabel-pass.md','harness/cd_sdp1.py','harness/cd_sdp1_bv.py',
        'harness/cd_sdp1_out.json','harness/cd_sdp1_bv_d5_out.json','harness/cd_sdp1_bv_d6_out.json'}
    for k in EA:
        files.update((f'artifacts/expanded-cycle1-{k}.md',DATA+f'ec_{k}.py',DATA+f'ec-{k}.json'))
    for k in QS:
        files.update((f'artifacts/quick-sweep-{k}.md',DATA+'qs_'+k.replace('-','_')+'.py',
                      f'pool/qs-results/qs-{k}.jsonl',f'pool/qs-results/qs-{k}-verdicts.jsonl'))
    return sorted(files)


def snapshot(files):
    need(sorted(files)==paths())
    return wire(dict(schema='archival-evidence/1',source_commit=REV,source_tree=TREE,edition=EDITION,
                     edition_references=POLICY,sha256={n:digest(v) for n,v in files.items()}))


def row_map(buf,col):
    records=[json.loads(t) for t in buf.splitlines()]
    result={x[col]:(j,x) for j,x in enumerate(records,1)}
    need(len(records)==len(result))
    return result


def produce(src):
    need(digest(snapshot(src))==HASH)
    families=row_map(src['pool/clusters.jsonl'],'id')
    pool=row_map(src['pool/pool.jsonl'],'id')
    events=list(map(json.loads,src['pool/results.jsonl'].splitlines()))
    need(len(families)==600 and families.keys()==pool.keys() and len(events)==422)
    extras={k:row_map(src[k],'entry') for k in src if k.startswith('pool/qs-results/')}
    out=[]
    for num,x in enumerate(events,1):
        i=x['entry']
        gate=x['gate']
        q=x['q']
        reading=x['reading']
        batch=x['batch']
        report=x['artefact']
        need(report in src and gate==('G0' if num<=416 else 'G1'))
        row=dict(entry=i,event_line=num,pool_line=pool[i][0],cluster_line=families[i][0],
                 snapshot_family=families[i][1]['family'],batch=batch,gate=gate,raw_q=q,raw_reading=reading,
                 corrected='correction' in x,report=report,fragment='',verdict_ref='',verdict='',
                 script='',record='',supplement='',support='',caution='',comparison='unverified')
        if num<=67:
            k=batch.lower().replace('-','')
            need(k in EA and report==f'artifacts/expanded-cycle1-{k}.md')
            data=DATA+f'ec-{k}.json'
            obj=json.loads(src[data])
            if i in obj.get('desk_scoping',{}):
                need(k=='eb6' and i not in obj)
                row.update(support='scope_only',supplement=data+'#/desk_scoping/'+i)
            else:
                need(i in obj)
                row.update(script=DATA+f'ec_{k}.py',record=data+'#/'+i,support='record')
                if i=='LV-07':
                    row.update(caution='shares_FIN-35')
                if k=='ea2':
                    row.update(supplement=data+'#/controls')
                if i=='ERD-16':
                    row.update(supplement=data+'#/ERD-16-certified-sets')
                if i=='FIN-05':
                    need(row['corrected'] and q==0.25)
                    row.update(supplement=row['record'],script=DATA+'ec_fin05_solver.py',
                               record=DATA+'ec-fin05.json#/violated_APs_exact_recount',caution='check_AP_denominator')
        elif num<=416:
            k=batch[3:].lower()
            need(k in QS and report==f'artifacts/quick-sweep-{k}.md')
            ref=f'pool/qs-results/qs-{k}'
            frag,copy=extras[ref+'.jsonl'][i]
            loc,v=extras[ref+'-verdicts.jsonl'][i]
            need(copy==x and v['q']==q)
            row.update(fragment=ref+'.jsonl#L'+str(frag),verdict_ref=ref+'-verdicts.jsonl#L'+str(loc),
                       verdict=v['verdict'],script=DATA+'qs_'+k.replace('-','_')+'.py',support='report')
            if q==0:
                need(v['verdict']=='KILL' or (v['verdict']=='PARK' and k in ('sim','small')))
                row.update(support='not_run',script='',caution='no_measurement')
                if i=='ERD-27':
                    row.update(caution='gate_closed')
            elif k=='sdp':
                row.update(support='record',record=DATA+'qs-sdp.json#/entries/'+i)
            elif i in ('313','314'):
                row.update(script=DATA+'ec_sieve.py',support='helper',caution='driver_unresolved')
            elif i=='328':
                need(q==0.25 and reading=='STATEMENT-MISMATCH')
                row.update(caution='statement_mismatch')
            elif i=='FIN-17':
                row.update(caution='reference_conflict')
            elif i in ('NT-32','ERD-17'):
                row.update(caution='shared_followup_only')
        else:
            need(batch=='CD-SDP1' and report=='artifacts/cd-sdp1-first-clarabel-pass.md')
            raw='harness/cd_sdp1_out.json#/entries/'
            row.update(support='record',script='harness/cd_sdp1.py',record=raw+i)
            if i in ('497','FIN-12'):
                row.update(script='harness/cd_sdp1_bv.py',record='harness/cd_sdp1_bv_d6_out.json#/entry',
                           supplement='harness/cd_sdp1_bv_d5_out.json#/entry',caution='shared_BV_outputs')
            if i=='599':
                row.update(supplement=raw+'599-1AB')
        need(not row['script'] or row['script'] in src)
        for field in ('record','supplement'):
            if row[field]:
                file,ptr=row[field].split('#/')
                a=json.loads(src[file])
                for key in ptr.split('/'):
                    a=a[key]
                need(a is not None)
        if row['support']=='not_run':
            state='unexecuted'
        elif row['support']=='scope_only':
            state='scoping'
        elif reading=='STATEMENT-MISMATCH':
            state='wrong_statement'
        else:
            state='linked_output' if row['record'] else 'reported_only'
        row['execution_evidence']=state
        out.append(row)
    totals=Counter(r['support'] for r in out)
    need(totals==dict(record=79,scope_only=7,not_run=54,helper=2,report=280))
    flat_without_run=sum(r['support']=='not_run' and r['raw_reading']=='FLAT' for r in out)
    need(flat_without_run==48 and len({r['entry'] for r in out})==416)
    summary=[]
    for batch in dict.fromkeys(x['batch'] for x in out):
        rows=[r for r in out if r['batch']==batch]
        tally=Counter(x['support'] for x in rows)
        summary.append(dict(batch=batch,events=len(rows),**{k:tally[k] for k in sorted(totals)},
                            flat_without_run=sum(r['support']=='not_run' and r['raw_reading']=='FLAT' for r in rows)))
    return {'references.tsv':table(out),'batches.tsv':table(summary),'sources.json':snapshot(src)}


def read(folder):
    root=Path(folder).absolute()
    need(root.resolve()==root and root.is_dir())
    result={}
    for name in paths():
        p=root/name
        need(p.resolve()==p and p.is_file() and p.stat().st_size<4_000_000)
        result[name]=p.read_bytes()
    return result


def verify(folder):
    regenerated=produce(read(folder))
    for name,b in regenerated.items():
        p=ROOT/name
        need(p.resolve()==p and p.is_file() and p.read_bytes()==b)


if __name__=='__main__':
    try:
        need(len(sys.argv)==2 and sys.flags.isolated and sys.flags.no_site)
        verify(sys.argv[1])
    except Exception:
        print('Held. Use an exact source directory with the original file bytes.')
        raise SystemExit(2)
    print('Verified 422 event references, 416 IDs, 79 links to saved output, 54 unexecuted rows.')

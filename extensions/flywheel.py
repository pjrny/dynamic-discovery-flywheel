"""Inspect a frozen local kit without importing any extension into the launcher."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
import json, os, re, stat, subprocess, sys, tempfile

ROOT=Path(__file__).absolute().parent
PIN='8eb21e40530af5ba727e13a4a3ed1fb97457aec81d2de861cdcc75e88ce0ebf1'
COMMANDS=('list','verify','smoke','certificates','order','review','witnesses','recovery','sparse','finite','release','history')
def require(ok):
    if not ok:raise ValueError('check failed')
def digest(b):return sha256(b).hexdigest()
def encode(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(pairs):
    d=dict(pairs)
    require(len(pairs)==len(d))
    return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def entry(p,directory=False):
    info=p.lstat()
    require(not getattr(info,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0x400) and
            (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)))
def read(p,limit=500000):
    entry(p)
    with p.open('rb') as f:b=f.read(limit+1)
    require(0<len(b)<=limit)
    return b
def safe(k):
    p=PurePosixPath(k)
    require(p.parts and p.as_posix()==k and not p.is_absolute() and
            all(re.fullmatch(r'[A-Za-z0-9_.-]+',a) and a not in ('.','..') for a in p.parts))
    return p
def verify():
    entry(ROOT,True)
    raw=read(ROOT/'kit.json')
    lock=parse(raw)
    require(encode(lock)==raw)
    launcher=lock.pop('launcher_sha256')
    require(digest(encode(lock))==PIN and digest(read(ROOT/'flywheel.py'))==launcher)
    expected=dict(lock['guides'])
    expected.update({'kit.json':digest(raw),'flywheel.py':launcher})
    manifests={}
    for name,meta in lock['modules'].items():
        require(re.fullmatch('df-[a-z]+',name))
        entry(ROOT/name,True)
        key=name+'/MANIFEST.json'
        data=read(ROOT/key)
        require(digest(data)==meta['sha256'])
        expected[key]=digest(data)
        m=parse(data)
        require(m['schema']==meta['schema'] and ('files' in m)!=('members' in m))
        manifests[name]=m
        members=m.get('files',m.get('members'))
        require(len(members)==meta['members'])
        for path,h in members.items():
            label=name+'/'+safe(path).as_posix()
            require(label not in expected and re.fullmatch('[0-9a-f]{64}',h))
            expected[label]=h
    require(len({k.casefold() for k in expected})==len(expected)==lock['file_count'])
    dirs={str(p) for k in expected for p in safe(k).parents if str(p)!='.'}
    payload={}
    def inspect(base):
        for path in base.iterdir():
            k=path.relative_to(ROOT).as_posix()
            if k in dirs:
                entry(path,True)
                inspect(path)
            else:
                require(k in expected)
                b=read(path)
                require(digest(b)==expected[k])
                payload[k]=b
    inspect(ROOT)
    require(set(payload)==set(expected))
    lab=expected['df-lab/MANIFEST.json']
    for m in manifests.values():
        if 'parent_lab' in m:require(m['parent_lab']==lab)
    for k,h in manifests['df-checks']['dependencies'].items():require(expected['df-lab/'+k]==h)
    for k,h in manifests['df-compare']['imported_versions'].items():
        require(k.startswith('extensions/') and expected[k[11:]]==h)
    native=parse(payload['df-lab/frameworks/native.json'])
    history=parse(payload['df-learning/original.json'])
    reg=parse(payload['df-lab/taxonomy/registry.json'])
    require(native['commit']==history['commit']==lock['original'] and native['tree']==history['tree']
            and native['live'] is False and native['taxonomy'] is None and native['historicalAssumptionSet'] is None
            and reg['automatic_mapping'] is False and len(history['files'])==58)
    require(native['edition']==history['edition']==manifests['df-checks']['framework'] and
            native['pins']['docs/governance-v2-enacted.md']==manifests['df-checks']['governance'] and
            native['pins']['docs/risk-reward-layer.md']==manifests['df-checks']['rubric'])
    return payload,lock,history

def history_inputs(folder,history):
    require(not folder.startswith(('//','\\\\')))
    root=Path(folder).absolute()
    for parent in reversed([root,*root.parents]):entry(parent,True)
    data={}
    for name,h in history['files'].items():
        p=safe(name)
        for folder in p.parents:entry(root/folder,True)
        b=read(root/p,4000000)
        if digest(b)!=h:b=b.replace(b'\r\n',b'\n')
        require(digest(b)==h)
        data['archive/'+name]=b
    return data

def run(base,folder,script,*args):
    env={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR','TEMP','TMP','TMPDIR','LANG','LC_ALL')}
    child=subprocess.run([sys.executable,'-I','-B','-S',script,*args],cwd=base/folder,
        stdin=subprocess.DEVNULL,capture_output=True,env=env,timeout=90)
    require(not child.returncode and len(child.stdout)<1000000)
    return child.stdout

def execute(payload,command,inputs):
    # Stage only bytes that passed the ledger and membership checks.
    require(sys.version_info[:2]==(3,12))
    with tempfile.TemporaryDirectory() as d:
        base=Path(d)
        if command=='review':
            require(not inputs)
            payload={name:b for name,b in payload.items() if name.startswith('df-review/')}
        if command=='witnesses':
            require(not inputs)
            payload={name:b for name,b in payload.items() if name.startswith('df-witnesses/')}
        if command=='recovery':
            require(not inputs)
            payload={name:b for name,b in payload.items() if name.startswith('df-recovery/')}
        if command=='sparse':
            require(not inputs)
            payload={n:b for n,b in payload.items() if n.startswith('df-sparse/') or
                     n in ('df-lab/frameworks/__init__.py','df-lab/taxonomy/__init__.py')}
        if command=='finite':
            require(not inputs)
            payload={n:b for n,b in payload.items() if n.startswith('df-finite/')}
        for name,b in {**payload,**inputs}.items():
            p=base/safe(name)
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f:f.write(b)
        if command=='history':
            summary=parse(run(base,'df-learning','history.py','summary',str(base/'archive')))
            return dict(kind='archival',files_verified=len(inputs),summary=summary)
        if command=='review':
            view=parse(run(base,'df-review','test_review.py'))
            require(view['kind']=='generated' and type(view['passed']) is int and view['passed']>=20
                    and type(view['admissions']) is int and view['admissions']==0 and view['scientific_q'] is None)
            return view
        if command=='witnesses':
            view=parse(run(base,'df-witnesses','test_vectors.py'))
            require(encode(view)==encode(dict(kind='generated',passed=58,profiles=5,
                    rejected=40,admissions=0,scientific_q=None)))
            return view
        if command=='recovery':
            view=parse(run(base,'df-recovery','test_resume.py'))
            require(encode(view)==encode(dict(kind='generated',passed=87,slots=600,admissions=0,scientific_q=None)))
            return view
        if command=='sparse':
            test=parse(run(base,'df-sparse','test_enrollment.py'))
            summary=test['summary']
            require(test['fixture']=='generated' and test['passed']==len(set(test['tests']))==105
                    and test['actual_starts']==test['external_spend_usd']==0
                    and [summary[k] for k in ('slots','enrolled','excluded','opened','paired_groups')]==[600,12,588,6,4]
                    and summary['q'] is None and not summary['admit'] and not summary['can_dispatch'])
            return dict(kind='generated',passed=test['passed'],slots=600,enrolled=12,checked_pairs=6,
                        linked_groups=4,admissions=0,scientific_q=None)
        if command=='finite':
            view=parse(run(base,'df-finite','check.py','examples'))
            require(encode(view)==encode(dict(checked=34,source='generated',scientific_q=None,admitted=False)))
            return view
        if command=='order':
            view=parse(run(base,'df-order','test_guard.py'))
            require(view['kind']=='generated' and type(view['passed']) is int and view['passed']>=136
                    and view['admissions']==0 and view['scientific_q'] is None)
            return view
        if command=='certificates':
            view=parse(run(base,'df-certificates','check_examples.py'))
            require(view['kind']=='generated' and view['scientific_q'] is None and not view['admitted'])
            c=view['checks']
            require(c['profile_rows']==29 and c['retained_coefficients']==190 and c['graph']['graph_masks']==32768
                    and c['graph']['changed_six_edge']==60 and c['mutations']==dict(profile_rejected=103,graph_rejected=19))
            return view
        roles=parse(run(base,'df-lab','run.py','demo'))
        require(roles['kind']=='synthetic' and not roles['independent'] and roles['reply_recovered']
                and roles['scientific_q'] is None and not roles['admitted'])
        protocol=run(base,'df-relay','exercise.py','freeze').decode().strip()
        demo=parse(run(base,'df-relay','exercise.py','demo'))
        require(protocol==demo['protocol'] and demo['outputs_equal'] and demo['unrelated_equal']
                and demo['scientific_q'] is None and demo['admissions']==demo['spend_usd']==0)
        c,s=demo['cooperative'],demo['sealed']
        require(c['link_count']==1 and s['link_count']==0 and c['subject']['dependency']==c['source']['receipts'][0])
        return dict(kind='generated',roles=roles['roles'],resume_checked=True,matched_outputs=True,unrelated_equal=True,
             generated_items=demo['scope'],source_remaining=demo['source_remaining'],cooperative_claims=c['subject']['claims'],
             sealed_claims=s['subject']['claims'],independent_corroboration=False,fixture_protocol=protocol)


def historical_report(kit,history):
    # Verify a single historical snapshot. Other editions may coexist alongside it.
    spec=kit['report']
    require(spec['edition']==kit['framework']==history['edition'] and
            spec['directory']=='reports/'+kit['framework'] and len(spec['members'])==10)
    root=ROOT.parent/'reports'
    entry(root,True)
    folder=root/safe(spec['edition'])
    entry(folder,True)
    wanted=spec['members']
    require({p.name for p in folder.iterdir()}==set(wanted))
    result={}
    for name,h in wanted.items():
        require(len(safe(name).parts)==1)
        data=read(folder/name)
        require(digest(data)==h)
        result['report/'+name]=data
    require(parse(result['report/original.json'])==history)
    view=parse(result['report/snapshot.json'])
    require(view['source_commit']==kit['original'] and view['source_tree']==history['tree'] and
            view['source_manifest']==digest(result['report/original.json']) and
            view['counts']==dict(cases=600,events=422,ids_with_events=416,ids_without_events=184,inputs=58,verdicts=600)
            and sum(view['fragments'].values())==27 and view['fragments_counted_as_gate_events']==0 and
            view['new_grades']==view['independent_comparisons']==0 and len(view['event_context'])==11
            and all(v is None for v in view['event_context'].values()))
    require(set(view['files'])=={'cases.tsv','events.tsv','families.tsv','fragments.tsv'})
    for key,h in view['files'].items():
        require(digest(result['report/'+key])==h)
    return result,view


def check_release(kit,history,payload,folder):
    report,view=historical_report(kit,history)
    summary=dict(kind='historical',report_files=len(report),scope='package_bytes',
                 package_files=len(payload)+len(report),counts=view['counts'],separate_fragments=27,
                 report_binding=digest(encode(kit['report'])),rebuilt_outputs=0,unknown_event_fields=11)
    audit=kit['evidence']
    require(audit['directory']=='reports/evidence-'+kit['framework'] and len(audit['members'])==6)
    location=ROOT.parent/safe(audit['directory'])
    entry(location,True)
    require({p.name for p in location.iterdir()}==set(audit['members']))
    for name,h in audit['members'].items():
        require(len(safe(name).parts)==1 and digest(read(location/name))==h)
    summary.update(evidence_files=6,evidence_scope='package_bytes',package_files=summary['package_files']+6)
    if folder is not None:
        inputs=history_inputs(folder,history)
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            for name,b in {**report,**inputs}.items():
                p=base/safe(name)
                p.parent.mkdir(parents=True,exist_ok=True)
                with p.open('xb') as stream:stream.write(b)
            original=parse(run(base,'report','rebuild.py',str(base/'archive')))
            require(original==dict(verified=True,source=kit['original'],counts=view['counts'],tables=5))
        summary.update(scope='public_snapshot_rebuilt',rebuilt_outputs=5)
    return summary


def main(argv):
    require(sys.flags.isolated and sys.dont_write_bytecode and argv and argv[0] in COMMANDS)
    cmd=argv[0]
    require(len(argv) in ((1,2) if cmd=='release' else (2,) if cmd=='history' else (1,)))
    payload,kit,history=verify()
    result=dict(status='verified',command=cmd,kit=PIN,original=kit['original'],files=len(payload),
        modules=len(kit['modules']),study_starts=0,scientific_q=None,admissions=0,external_spend_usd=0,
        native_inputs='not requested',deployment=False)
    if cmd=='list':result['catalog']=kit
    elif cmd=='release':
        result['result']=check_release(kit,history,payload,argv[1] if len(argv)==2 else None)
        if len(argv)==2:result['native_inputs']='verified'
    elif cmd in ('history','smoke','certificates','order','review','witnesses','recovery','sparse','finite'):
        data=history_inputs(argv[1],history) if cmd=='history' else {}
        result['result']=execute(payload,cmd,data)
        if data:result['native_inputs']='verified'
    return result

if __name__=='__main__':
    try:output=encode(main(sys.argv[1:]))
    except (ValueError,KeyError,IndexError,TypeError,OSError,subprocess.SubprocessError,RecursionError):
        print('{"status":"held","usage":"python -I -B extensions/flywheel.py list|verify|order|review|witnesses|recovery|sparse|finite|smoke|certificates|release [PATH]|history PATH"}')
        sys.exit(2)
    sys.stdout.buffer.write(output)

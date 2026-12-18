"""Finite development measurements over JSON. No background activity or external services."""
import sys,json,hashlib,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
KINDS=('rectangle','orders','greedy','censor')
MAX=262144
def require(ok):
    if not ok:raise ValueError('hold')
def encode(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(x):return sha(encode(x))
def integer(s):
    require(len(s)<=12)
    return int(s)
def refuse(*args):raise ValueError('hold')
def object_map(pairs):
    d=dict(pairs);require(len(d)==len(pairs))
    return d
def read(b):
    require(len(b)<=MAX)
    return json.loads(b.decode('utf8'),object_pairs_hook=object_map,parse_int=integer,
                      parse_constant=refuse,parse_float=refuse)

ANCHOR = 'e7f47f861d15022e9c7a57597f3b5daf557a6e15eee703c9414d2fade9c1be99'
def enforce_release(raw,m):
    require(encode(m)+b'\n'==raw)
    # Remove the circular self-reference. Commit to all other bytes and the
    # runner template, including this check, with just its anchor zeroed.
    own=(D/'measure.py').read_bytes()
    marker=("ANCHOR = '"+ANCHOR+"'").encode()
    require(own.count(marker)==1 and sha(own)==m['files']['measure.py'])
    masked=own.replace(marker,marker.replace(ANCHOR.encode(),b'0'*64))
    files=dict(m['files'])
    files['measure.py']=sha(masked)
    require(pin(dict(m,files=files))==ANCHOR)

def inventory():
    path=D/'MANIFEST.json'
    require(not path.is_symlink())
    raw=path.read_bytes()
    m=read(raw)
    enforce_release(raw,m)
    files={}
    for f in D.rglob('*'):
        require(not f.is_symlink() and not getattr(f,'is_junction',lambda:False)() and f.resolve().is_relative_to(D))
        if f.is_file() and f!=path:
            files[f.relative_to(D).as_posix()]=sha(f.read_bytes())
    require(files==m['files'] and m['schema']=='finite-measurements/1')
    lab=D.parent/'df-lab'
    for fn,val in m['dependencies'].items():
        target=lab/fn
        require(target.resolve().is_relative_to(lab.resolve()) and not target.is_symlink() and sha(target.read_bytes())==val)
    return m
def component(kind,manifest):
    require(kind in KINDS)
    name='engine/'+kind+'.py'
    path=D/name
    require(sha(path.read_bytes())==manifest['files'][name])
    spec=importlib.util.spec_from_file_location('finite_'+kind,path)
    unit=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(unit)
    return unit
def profile(kind,args,m):
    key='engine/'+kind+'.py'
    controls='tests/test_'+kind+'.py'
    source=m['files'][key]
    rules=read((D/'contracts.json').read_bytes())
    term=rules['methods'][kind]
    return dict(schema='development-context/1',release=m['edition'],unit=kind,
        framework=m['framework'],governance=m['governance'],rubric=m['rubric'],
        runtime=dict(interpreter=sys.implementation.name,version=list(sys.version_info[:3])),
        architecture=pin([rules['architecture'],m['files']['measure.py']]),
        taxonomy=m['dependencies']['taxonomy/registry.json'],registry=m['files']['contracts.json'],
        assumptions=pin(term['assumptions']),axioms=pin(term['axioms']),
        input=pin(args),measurement=pin(term['measurement']),
        method=pin([source,term['proposal'],'propose']),evaluator=pin([source,term['verification'],'check']),
        controls=m['files'][controls],manifest=pin(m),evidence_class='development_input')
def validate(kind,args,m):
    require(type(args) is dict and kind in KINDS and len(encode(args))<=MAX)
    require(read(encode(args))==args)
    return component(kind,m)
def create(kind,args,m):
    engine=validate(kind,args,m)
    context=profile(kind,args,m)
    proposal=engine.propose(args)
    require(engine.check(args,proposal) is True and pin(args)==context['input'])
    body=dict(context=context,context_id=pin(context),result=proposal,result_id=pin(proposal),
        checked=True,scientific_grade=None,admitted=False,dispatch=False)
    return dict(body,receipt=pin(body))
def check(kind,args,receipt,m):
    engine=validate(kind,args,m)
    require(type(receipt) is dict and set(receipt)=={'context','context_id','result','result_id',
        'checked','scientific_grade','admitted','dispatch','receipt'})
    body={k:v for k,v in receipt.items() if k!='receipt'}
    expected=profile(kind,args,m)
    require(body['checked'] is True and body['scientific_grade'] is None and body['admitted'] is False and body['dispatch'] is False)
    require(pin(body)==receipt['receipt'] and encode(body['context'])==encode(expected)
        and pin(expected)==body['context_id'] and pin(body['result'])==body['result_id'])
    require(engine.check(args,body['result']) is True and pin(args)==expected['input'])
    return dict(status='verified_development_receipt',receipt=receipt['receipt'],admitted=False)
def main():
    require(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize)
    require(sys.argv[1:] in (['propose'],['verify']))
    obj=read(sys.stdin.buffer.read(MAX+1));m=inventory()
    require(type(obj) is dict)
    if sys.argv[1]=='propose':
        require(set(obj)=={'kind','args'})
        out=create(obj['kind'],obj['args'],m)
    else:
        require(set(obj)=={'kind','args','receipt'})
        out=check(obj['kind'],obj['args'],obj['receipt'],m)
    b=encode(out)
    if sys.argv[1]=='propose':require(len(b)+len(encode(obj))+32<=MAX)
    sys.stdout.buffer.write(b+b'\n')
if __name__=='__main__':
    try:main()
    except Exception:
        print('{"status":"held"}')
        sys.exit(2)

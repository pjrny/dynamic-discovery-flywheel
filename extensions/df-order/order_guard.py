"""Synthetic ordered family review. No solver, grade or activation."""
from hashlib import sha256
from pathlib import Path
import json
import re
import sys

PACKAGE = "df-order/0.1.0"
SCHEMA = "ordered-review/1"
EDITION = "fw-2026-12-09-r2"
NATIVE = "ea91f118396c79199bc4e954ff6f593dbc3d37f8"
PARENT_LAB = "1c9a09f873030d88891865ebd44c7a4127fe76c313e4bebd4683ac7f51dfd5af"
MAP_PIN = "3f5c9311e2ea08b54c0aa9083f9cf3407e870d41db422b54d8add63eb70af205"
PARTS = {
    "architecture": "b21a388a3ca3a968ac0bebb69f8fdf152d3c987ad804756032e6db4b431168cb",
    "crosswalk": "9715a2ba3b1b7c2ad8ea0a7d4eed78cd572d7161ca5b9115dc7f41ce69d1ccc6",
    "framework": "8fd97f0cc24e51b101bf1c87ec35e7a80db270070e53d8c05859ec4a2ac04268",
    "governance": "a5d19d469eee623969db46867dde59705aed38449350064098710fc517ed61ba",
    "registry": "8b98ca1e707c3275432dc845cffcf0ccbce6d2aa45ebc046d7a7c9bbefd99479",
    "rubric": "370a7a9ea19991ae03629ae653ee2ef7bec7fb4cad3335a840c3418ea8061f3d",
    "taxonomy": "57517fb41334d9fcf46af0e3b4ffc7effe9938ef90372330bb9997d83402210c"
}
EXPECTED_RELEASE = "66d6e3ba6ffc4c7568d8ac75d821e2ff6ec9384a1a1ce5df82b32b33ace6783e"
DEPENDENCIES = {
    "MANIFEST.json": "1c9a09f873030d88891865ebd44c7a4127fe76c313e4bebd4683ac7f51dfd5af",
    "agents/engine.py": "078c91ceb9dcab00ad9c53b6e7aa4516b512aae0c90681f3cc94ad174f0fe76b",
    "agents/worker.py": "336c6f9d449da63b849a72c2f93b2765bb97c174dacc67ded819e979728f6b6a",
    "frameworks/__init__.py": "ee985f9e619c39390b14191c67830b95ceb8f6c64bc50cb1c79ee499d01b090a",
    "frameworks/compatibility.json": "b6554fdb8755636c71ecc75f49cbf07d267475b643b8550a03cfa8c3a60c020e",
    "frameworks/native.json": "6448be525a72f704552f58f3e6d6ca3e7b9353fc23536b5e92e0053d9b7a60d6",
    "ledger/store.py": "cc7077314703a452ae33fdac2c0f8762980cdcd6ee5086b2c622d1025dd4c191",
    "models/__init__.py": "3e89715407c75efa71e59ac923de68cc12ff4f6471f90d334d6eca76c2b52a04",
    "models/catalog.json": "1fe8ccafb95fe0ab7d188575d63c6ce6c371a0083c0ddbd411f9f54e9bceea92",
    "rules/policy.json": "4b3677a6985ba618a429e6088aa19a698dc7b3592f159983cf0f15bc50f9b933",
    "run.py": "4a16d0d2477c2e705c376f7146c565a901fc22282abefc76f1a29be369a95ad8",
    "taxonomy/__init__.py": "57517fb41334d9fcf46af0e3b4ffc7effe9938ef90372330bb9997d83402210c",
    "taxonomy/registry.json": "cc23d615087601ea56c4a0eff345fadceea0c7f005d391ec980e495a2d6c1362"
}

def _helpers():
    base = Path(__file__).resolve().parent.parent / 'df-lab'
    try:
        base.lstat()
    except FileNotFoundError:
        return 'standalone'
    if not base.is_dir() or base.resolve() != base:
        raise ValueError('lab directory')
    for name, expected in DEPENDENCIES.items():
        p = base / name
        if p.resolve() != p or not p.is_file() or sha256(p.read_bytes()).hexdigest() != expected:
            raise ValueError('lab dependency ' + name)
    for key in ('taxonomy', 'frameworks'):
        names = {Path(name).name for name in DEPENDENCIES if name.startswith(key + '/')}
        if key in sys.modules or {p.name for p in (base/key).iterdir()} != names:
            raise ValueError('unexpected helper')
    sys.path.insert(0, str(base))
    try:
        import taxonomy
        import frameworks
    finally:
        sys.path.pop(0)
    for module in (taxonomy, frameworks):
        if Path(module.__file__).resolve() != base/module.__name__/'__init__.py':
            raise ValueError('helper origin')
    return 'sibling'


SOURCE = _helpers()
if SOURCE == 'sibling':
    from taxonomy import pin, valid, require
    from frameworks import WORK, binding, context
else:
    def require(condition, why):
        if not condition:
            raise ValueError(why)

    def pin(value):
        return sha256(json.dumps(value, sort_keys=True, separators=(',',':'),
                                 ensure_ascii=False, allow_nan=False).encode('utf-8')).hexdigest()

    def valid(digest):
        return type(digest) is str and re.fullmatch('[0-9a-f]{64}',digest) is not None and len(set(digest))>1

    RELEASE=('architecture','framework','governance','rubric','taxonomy','registry','crosswalk')
    WORK=('contract','pool','statement','stage','family','method','implementation','evaluator',
          'controls','target','scope','assumptions','axioms','measurement','coverage','seed',
          'budget','evidence','visibility','runtime','model','prompt','guardrails')
    def binding(parts, tested):
        require(type(parts) is dict and set(parts)==set(RELEASE) and all(valid(x) for x in parts.values()), 'release pins')
        handle=pin(['compatibility/1',parts])
        require(tested.get(handle)=='tested','incompatible or unverified')
        return handle

    def context(release, work):
        require(valid(release) and type(work) is dict and set(work)==set(WORK) and
                all(valid(x) for x in work.values()),'incomplete context')
        return pin(['context/1',release,work])

RELEASE_ID = binding(PARTS, {EXPECTED_RELEASE: 'tested'})
CODE = sha256(Path(__file__).read_bytes()).hexdigest()
FAMILIES={'ALG','SIEVE','ENUM','OPT','SIM'}


def shape(v,cols):
    require(type(v) is dict and set(v)==set(cols.split()),'shape')


def prepare(plan,prior):
    """Validate the independently held pre-observation commitment."""
    shape(plan,'schema software release cycle family mode rule common ordered')
    require(plan['schema']==SCHEMA and plan['software']==CODE and plan['release']==RELEASE_ID,
            'version')
    require(type(plan['family']) is str and plan['family'] in FAMILIES and
            plan['mode'] in ('ordinary','exhaustive') and
            plan['rule']==pin(['reported-conformance/1',MAP_PIN,plan['family'],plan['mode']]), 'rule')
    q=plan['ordered']
    require(valid(plan['cycle']) and type(q) is list and 30<=len(q)<=600,'family or cycle')
    ids=set()
    units=set()
    statements=set()
    for x in q:
        shape(x,'case unit statement')
        require(all(valid(v) for v in x.values()) and x['case'] not in ids and x['unit'] not in units,
                'identity or dependent evidence')
        require(x['statement'] not in statements,'statement alias')
        statements.add(x['statement'])
        ids.add(x['case'])
        units.add(x['unit'])
    common=plan['common']
    require(type(common) is dict and set(common)==set(WORK)-{'statement','seed'}
            and all(valid(v) for v in common.values()) and common['pool']==pin(q)
            and common['family']==pin(plan['family']) and common['stage']==pin('synthetic')
            and common['evidence']==pin('fixture') and common['visibility']==pin('development-only'),
            'context')
    require(valid(prior) and pin(plan)==prior,'registration drift')
    return {x['case']:context(RELEASE_ID,dict(common,statement=x['statement'],
              seed=pin([prior,x['case']]))) for x in q}


def snapshot(rows):
    return pin(['ordered-snapshot/1',rows])


def review(plan,prior,rows,head):
    """Head and prior must come from an independent custodian. No acceptance path for history."""
    contexts=prepare(plan,prior)
    require(type(rows) is list and len(rows)==len(contexts) and valid(head) and snapshot(rows)==head,
            'closed snapshot')
    joined={}
    used=set()
    for x in rows:
        shape(x,'case context registration unit controls control_ok event artifact checker evidence status tag conforms')
        case=x['case']
        require(valid(case) and case in contexts and case not in joined,'duplicate or missing case')
        require(x['context']==contexts[case] and x['registration']==prior and
                x['controls']==plan['common']['controls'],'work or control changed')
        require(x['status'] in ('checked','unscored'),'unresolved or withdrawn')
        require(valid(x['event']) and x['event'] not in used,'event reuse')
        used.add(x['event'])
        if x['status']=='unscored':
            require(valid(x['evidence']) and x['evidence'] not in used and
                    all(x[k] is None for k in ('conforms','tag','artifact','checker','control_ok')),'unscored')
            used.add(x['evidence'])
        else:
            require(x['control_ok'] is True,'failed or missing control')
            require(x['tag'] in ('bound','sieve','sampled') and type(x['conforms']) is bool,
                    'missing classification')
            require(plan['family']!='SIM' or x['tag']=='sampled','simulation scope')
            for k in ('artifact','checker','evidence'):
                require(valid(x[k]) and x[k] not in used,'duplicate evidence')
                used.add(x[k])
        joined[case]=x
    # Receipt arrival order cannot choose the sample. Validate even the portion after ten.
    selected=[]
    excluded={'unscored':0,'sampled':0}
    for slot in plan['ordered']:
        x=joined[slot['case']]
        require(x['unit']==slot['unit'],'unit')
        if x['status']=='unscored':
            excluded['unscored']+=1
        elif plan['mode']=='exhaustive' and x['tag']=='sampled':
            excluded['sampled']+=1
        else:
            selected.append(x)
    first=selected[:10]
    inconsistent=sum(x['conforms'] is False for x in first)
    state='inconsistent' if inconsistent else ('insufficient' if len(first)<10 else 'review_only')
    later=sum(x['conforms'] is False for x in selected[10:])
    if state=='review_only' and later:
        state='later_exception'
    return dict(schema=SCHEMA,registration=prior,head=head,state=state,
                selected_digest=pin([x['event'] for x in first]),eligible=len(selected),
                excluded=excluded,observed=len(first),violations_in_prefix=inconsistent,
                later_exceptions=later,
                allow_reduced_check=False,dispatch=False,new_grade=None,activate=False)

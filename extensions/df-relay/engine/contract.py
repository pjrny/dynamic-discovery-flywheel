"""Trusted synthetic controls and their exact comparison contract. No external data loader."""
from hashlib import sha256
from pathlib import Path
import json, sys, secrets
from itertools import combinations

ROOT=Path(__file__).resolve().parents[1]
KIT=ROOT.parent/'df-lab'
sys.path.insert(0,str(KIT))
from ledger import store as record
from methods import finite
from frameworks import context, binding, WORK
from taxonomy import valid, cover
pin=record.pin
Hold=record.LedgerError
need=record._require
token=lambda:secrets.token_hex(32)
file_hash=lambda f:sha256(f.read_bytes()).hexdigest()
MANIFEST='1c9a09f873030d88891865ebd44c7a4127fe76c313e4bebd4683ac7f51dfd5af'
# Validated below against the exact kit manifest bytes.
def source_lock():
    manifest=KIT/'MANIFEST.json'
    need(file_hash(manifest)==MANIFEST,'kit manifest mismatch')
    m=json.loads(manifest.read_bytes())
    need(all(file_hash(KIT/f)==h for f,h in m['files'].items()),'kit drift')
    return {x.relative_to(ROOT).as_posix():file_hash(x) for x in
            sorted((ROOT/'engine').glob('*.py'))+[ROOT/'exercise.py']}

def graph(i):
    need(type(i) is int and 0<=i<1024,'development graph index')
    return dict(vertices=5,edges=[list(e) for j,e in enumerate(combinations(range(5),2)) if (i>>j)&1])

def corpus():
    # Fixed disjoint families for the endpoint, unrelated queue and fault injection.
    return [[graph(base+i) for i in range(16)] for base in (122,438,812)]

def make_plan():
    code=source_lock()
    declared=json.loads((KIT/'frameworks/native.json').read_bytes())
    group=corpus()
    parts=dict(architecture=pin(['relay-writer/4',code]),framework=declared['pins']['EXPORT-MANIFEST.md'],
        governance=pin([declared['pins']['docs/governance-v2-enacted.md'],file_hash(KIT/'rules/policy.json')]),
        rubric=declared['pins']['docs/risk-reward-layer.md'],taxonomy=file_hash(KIT/'taxonomy/__init__.py'),
        registry=file_hash(KIT/'taxonomy/registry.json'),crosswalk=pin(['no-transfer',1]))
    budget=dict(window_wall=10000,window_cpu=20000,problem_wall=4000,problem_cpu=8000,
        lease_wall=200,lease_cpu=400,minimum_overhead_ms=2,per_index_ms=3,max_attempts=3,cooldown_ms=250)
    # This is a new development combination. Its tests cannot extend approval to a live binding.
    release=pin(['compatibility/1',parts])
    contexts=[]
    for domain in group:
        v={k:pin(value) for k,value in dict(contract='synthetic-relay-4',pool=group,statement=domain,
            stage='check-all-matchings',family='finite.graph',method=['max-matching',finite.VERSION],
            implementation=file_hash(KIT/'methods/finite.py'),evaluator='decreasing edge subsets/1',
            controls=[list(t) for t in finite._fixtures('matching')],target='first lexicographic maximum matching',
            scope=[0,len(domain)],assumptions=file_hash(KIT/'profiles/finite.json'),axioms=[],
            measurement='ordered edges',coverage='every index once',seed='deterministic',budget=budget,
            evidence='development',visibility='cooperation within approved peer set only',
            runtime=[sys.version.split()[0],file_hash(Path(sys.executable))],model='none',prompt='none',
            guardrails=file_hash(KIT/'rules/policy.json')).items()}
        a=context(release,v)
        b=context(release,dict(v,visibility=pin('isolated control')))
        contexts.append(dict(case=pin(domain),pins=v,cooperative=a,sealed=b))
    return dict(schema='relay-lab/4',kit=MANIFEST,parts=parts,proposed_binding=release,classes=contexts,limits=budget,
                stress_limits=dict(problem_wall=600,problem_cpu=1200),
                policy=dict(first_attempt_only=True,threshold_ms=10,initial=2,extended=4,change_after_complete_segment=True,range=[0,16],
                    direction=['first','second'],fresh=True,conflict='stop linked lanes',permitted=['width'],training=False,claims='no quality inference'),
                source='generated controls only',approval=False,code=code,expected=dict(equal=True,complete=True,
                    single_width_change=True,lower_synthetic_fixed_cost=True,admitted=False,scientific_q=None))

def verify_plan(plan):
    need(pin(plan)==pin(make_plan()),'unknown development setup')
    need((ROOT/'protocol.json').read_bytes()==(json.dumps(plan,sort_keys=True,indent=2)+'\n').encode(),'unregistered protocol')

def check_vector(domain,lo,outputs,controls):
    tests=finite._fixtures('matching')
    expected=[answer for data,answer in tests]
    if pin(controls)!=pin(expected) or any(pin(finite.reference('matching',data))!=pin(answer) for data,answer in tests):
        return 'control_failed'
    actual=[finite.reference('matching',graph) for graph in domain[lo:lo+len(outputs)]]
    if pin(actual)!=pin(outputs):return 'disagreement'
    return 'checked'

def card_body(domain,lo,hi):
    need(type(lo) is int and type(hi) is int and 0<=lo<hi<=len(domain)==16 and hi-lo<=4,'bounds')
    return dict(bounds=[lo,hi],inputs=domain[lo:hi],controls=[data for data,_ in finite._fixtures('matching')])

def audit_result(card):
    """Only synthetic arithmetic. This adapter receives no database, seals, actor IDs or prior outcomes."""
    need(type(card) is dict and set(card)=={'grant','bounds','inputs','controls'} and valid(card['grant']),'worker inputs')
    need(type(card['bounds']) is list and len(card['bounds'])==2 and
         all(type(i) is int for i in card['bounds']) and 0<=card['bounds'][0]<card['bounds'][1]<=16 and 1<=card['bounds'][1]-card['bounds'][0]<=4,'bounds')
    need(type(card['inputs']) is list and len(card['inputs'])==card['bounds'][1]-card['bounds'][0],'length')
    need(pin(card['controls'])==pin([data for data,_ in finite._fixtures('matching')]),'control inputs')
    return dict(grant=card['grant'],card_pin=pin(card),values=[finite.solve('matching',v) for v in card['inputs']],
                controls=[finite.solve('matching',v) for v in card['controls']],state='returned')

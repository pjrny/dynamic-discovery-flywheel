"""Offline coordinator. Only generated controls can enter this demonstration."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parent
if sys.flags.isolated:
    sys.path.insert(0,str(ROOT))
from taxonomy import pin, require, identity, cover
from frameworks import binding, context, check_history
from agents.engine import demonstrate, binding as actor_binding
from methods import checked
from ledger import Ledger, LedgerError

def read(rel):
    return json.loads((ROOT/rel).read_bytes())

def source(rel):
    return sha256((ROOT/rel).read_bytes()).hexdigest()

def components():
    check_history()
    native=read('frameworks/native.json')
    reg=read('taxonomy/registry.json')
    return dict(architecture=pin(['coordinator/1',source('run.py'),source('frameworks/__init__.py'),source('models/__init__.py'),source('models/catalog.json'),
                                 source('ledger/store.py'),source('agents/engine.py'),source('agents/worker.py')]),
        framework=pin([source('frameworks/native.json'),native['pins']['EXPORT-MANIFEST.md']]),
        governance=pin([native['pins']['docs/governance-v2-enacted.md'],source('rules/policy.json')]),
        rubric=native['pins']['docs/risk-reward-layer.md'],taxonomy=source('taxonomy/__init__.py'),
        registry=identity(reg['namespace'],reg['version'],source('taxonomy/registry.json')),
        crosswalk=pin([reg['crosswalk_version'],reg['reviews']]))

def fixture():
    return {'vertices':4,'edges':[[0,1],[0,2],[1,3]]}

def work():
    plan=actor_binding()
    return {k:pin(v) for k,v in dict(contract='single synthetic fixture/1',pool=[fixture()],statement=fixture(),
        stage='technical',family='finite',method='matching/1',implementation=source('methods/finite.py'),
        evaluator='enumerate-edge-subsets/1',controls=source('methods/test_methods.py'),target='max_cardinality_pair_list',
        scope=fixture(),assumptions=source('profiles/finite.json'),axioms=read('profiles/finite.json')['axiom_changes'],
        measurement='lexicographic',coverage='complete',seed='none',budget=[10000,10000],evidence='synthetic',
        visibility='sealed',runtime=list(sys.version_info[:3]),model='structural',prompt=plan['roles'],
        guardrails=source('rules/policy.json')).items()}

def demo():
    consent=read('frameworks/compatibility.json')
    require(not any(x['enabled'] for x in read('models/catalog.json')['optional']),'external adapter')
    require(consent['scope']=='synthetic only' and consent['live'] is False,'scope')
    release=binding(components(),consent['entries'])
    packet=work()
    require(packet['implementation']==consent['implementation'] and packet['assumptions']==consent['assumptions']
            and packet['controls']==consent['controls'],'method or protocol drift')
    ctx=context(release,packet)
    # No input from an actual archive, case store, model or controller is accepted.
    route=demonstrate(adapter='structural')
    require(route['state']=='review' and route['verification']['checked'] and not route['admissions'],'role controls')
    args=dict(case=pin(fixture()),stage='solver',context=ctx,mode='sealed',request=pin([ctx,'tutorial']),
              wall_ms=10000,cpu_ms=10000)
    budget=dict(wall_cap_ms=10000,cpu_cap_ms=10000)
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp).resolve()/'tutorial.sqlite'
        with Ledger(db,**budget) as store:
            grant=store.reserve(**args)
            w,c=time.monotonic_ns(),time.process_time_ns()
            try:
                answer=checked('matching',fixture())
                require(answer['technical_match'] and answer['q'] is None and answer['admitted'] is False,'controls')
                cover([[0,1]],0,1)
            except Exception:
                store.interrupt(grant)
                raise
            terminal=dict(status='checked',controls_passed=True,evidence=pin([ctx,grant,answer]),
                result=pin(answer['value']),wall_ms=1+(time.monotonic_ns()-w)//1000000,
                cpu_ms=1+(time.process_time_ns()-c)//1000000)
            receipt=store.finish(grant,**terminal)
        with Ledger(db,**budget) as store:
            require(store.finish(grant,**terminal)==receipt,'duplicate changed')
            try:
                store.reserve(**args)
            except LedgerError:
                pass
            else:
                raise ValueError('unexpected redispatch')
            close=store.close_window()
            store.verify(close)
            require(store.result_pin(receipt,closure=close)==terminal['result'],'recovery')
            summary=store.summary()
    return dict(kind='synthetic',review='technical only',release=release,context=ctx,roles=len(route['receipts']),
                value=answer['value'],role_demo_is_separate=True,independent=False,reply_recovered=True,
                evidence=receipt,closure=close,telemetry=summary,scientific_q=None,admitted=False)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('demo','history','versions'))
    action=parser.parse_args().action
    print(json.dumps({'demo':demo,'history':check_history,'versions':components}[action](),indent=2))

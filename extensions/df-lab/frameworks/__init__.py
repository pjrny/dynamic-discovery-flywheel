"""Comparability checks for private callers. Hashes never substitute for authorization."""
from taxonomy import require, valid, pin
from pathlib import Path
import json
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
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

def check_history():
    archive=(ROOT/'benchmarks/archive.json').read_bytes()
    lock=(ROOT/'frameworks/native.json').read_bytes()
    require(sha256(lock).hexdigest()=='6448be525a72f704552f58f3e6d6ca3e7b9353fc23536b5e92e0053d9b7a60d6'
            and sha256(archive).hexdigest()=='bb6aeb6b8a3671620c00e94707580e494dad070de87a7ebba791efba3b3e8e35',
            'unrecognized historical snapshot')
    index=json.loads(archive)
    native=json.loads(lock)
    rows=index['records']
    require(index['source']==native['commit'] and index['kind']=='historical' and not native['live'],'baseline')
    require(len(rows)==len({r['pool_id'] for r in rows})==600 and
            [r['source_row'] for r in rows]==list(range(1,601)),'cohort')
    require(len([r for r in rows if r['readings']])==416 and
            sorted(e['line'] for r in rows for e in r['readings'])==list(range(1,423)),'events')
    require(all(r['source_verdict'][0] in native['pins'] for r in rows) and
            len({tuple(r['source_verdict']) for r in rows})==600,'verdict')
    require(native['taxonomy'] is None and native['historicalAssumptionSet'] is None,'historical backfill')
    require(index['counts']==dict(triaged=600,readings=422,scored_ids=416,unscored=184),'totals')
    return index['counts']

def relation(left, right, authorized_contexts):
    """Classify two checked returns in one exact context. Only after authorized unlock."""
    require(type(authorized_contexts) in (set,frozenset) and all(valid(h) for h in authorized_contexts),'authorization')
    for v in (left,right):
        require(type(v) is dict and set(v)=={'context','run','arm','artifact','complete','verified',
            'dependencies','closed','mode','exposed','lineage'},'return shape')
        require(all(valid(v[k]) for k in ('context','run','arm','artifact','lineage')) and
                v['context'] in authorized_contexts and v['mode'] in ('sealed','cooperative'),'unknown')
        require(all(v[k] is True for k in ('complete','verified','closed')) and v['exposed'] is False,'held')
        require(type(v['dependencies']) is list and all(valid(h) for h in v['dependencies']),'dependency')
        require(not v['dependencies'] or v['mode']=='cooperative','leak')
    require(left['context']==right['context'] and left['mode']==right['mode'],'mismatch')
    require(left['run']!=right['run'] and left['arm']!=right['arm'],'duplicate')
    if left['mode']=='cooperative' or left['lineage']==right['lineage']:
        return 'dependent'
    return 'eligible_for_review'

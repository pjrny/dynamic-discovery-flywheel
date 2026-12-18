"""Verify one pinned report pack with no network, subprocesses, solvers or writes."""
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from math import comb, factorial, prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = 'packs/finite-44/manifest.json'
PACK_SHA = '311b4128b369a7b6d983860035d339ce64ae81bf90d169ee58153d626f9f7ba8'
REPORT = 'ledger/research-44/'
ARMS = ('Joint', 'Portable', 'Solo')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def read_pinned(path, expected):
    require(path.resolve() == path and path.is_relative_to(ROOT) and path.is_file(),
            'missing or redirected file')
    data = path.read_bytes()
    require(digest(data) == expected, f'content mismatch in {path.name}')
    return data


def load():
    # The caller cannot choose a new manifest, path or entry point.
    manifest = json.loads(read_pinned(ROOT / PACK, PACK_SHA))
    return {k: read_pinned(ROOT / k, h) for k, h in manifest['files'].items()}


def table(data, name):
    return list(csv.DictReader(io.StringIO(data[name].decode('utf-8-sig')),
                               delimiter='\t' if name.endswith('.tsv') else ','))


def index(rows, field):
    by_id = {row[field]: row for row in rows}
    require(len(rows) == len(by_id), f'duplicate {field}')
    return by_id


def context_check(data):
    ctx_bytes = data['packs/finite-44/context.json']
    ctx = json.loads(ctx_bytes)
    receipt = json.loads(data['ledger/research-44-verification.json'])
    require(receipt['reader_context_sha256'] == digest(ctx_bytes), 'reader version mismatch')
    require(receipt['status'] == 'archived' and receipt['admitted'] is False and
            receipt['q'] is None and receipt['supersedes'] is None, 'unexpected disposition')
    require(receipt['report_sha256'] == digest(data[REPORT + 'finite.json']), 'report mismatch')
    require(receipt['scope'] == {'360': 'six vertices', '398': 'order seven'}, 'scope mismatch')
    require(ctx['permissions'] == dict(network=False, process_launch=False,
                                       ledger_writes=False, model=False), 'unauthorized capability')
    for field in ('governance', 'rubric', 'taxonomy'):
        item = ctx[field]
        require(digest(data[item['source']]) == item['sha256'], field)
    require(ctx['registry']['namespace'] == 'public/native-evaluator-families' and
            ctx['registry']['sha256'] == digest(data['pool/clusters.jsonl']), 'registry')
    require(ctx['data']['pool'] == digest(data['pool/pool.jsonl']) and
            ctx['data']['report'] == receipt['report_sha256'], 'edition mismatch')
    require(all(ctx['assumptions'].get(k) and ctx['controls'].get(k)
                for k in receipt['scope']), 'incomplete premise or control')


def check_profiles(finite):
    require(finite['q'] is None and finite['agreed'] == list(ARMS), 'profile provenance')
    a, b = finite['360'], finite['398']
    red = a['red_coefficients']
    require(a['vertices'] == 6 and len(red) == comb(6, 3) + 1, '360 shape')
    require(all(type(c) is int and 0 <= c <= comb(20, i)
                for i, c in enumerate(red)), '360 coefficient')
    require(red == red[::-1] and sum(red) == a['total'] == 118784, '360 symmetry or total')
    cells = b['top_by_negatives']
    require(b['order'] == 7 and len(cells) == 7 and cells == cells[::-1], '398 order or reflection')
    for row in cells:
        require(len(row) == 10 and row[0] == factorial(6)
                and all(type(x) is int and x >= 0 for x in row), '398 cell')
    numerator = prod(factorial(3*j + 1) for j in range(7))
    denominator = prod(factorial(7 + j) for j in range(7))
    require(sum(map(sum, cells)) == b['total'] == 218348 and
            b['total'] * denominator == numerator, '398 product or total')


def history(data):
    native = [json.loads(line) for line in data['pool/results.jsonl'].splitlines()]
    count = Counter(row['entry'] for row in native)
    events = index(table(data, 'reports/fw-2026-12-09-r2/events.tsv'), 'line')
    links = index(table(data, 'reports/evidence-fw-2026-12-09-r2/references.tsv'), 'event_line')
    require(len(native) == len(events) == len(links) == 422 and len(count) == 416, 'coverage')
    for i, item in enumerate(native, 1):
        event, ref = events[str(i)], links[str(i)]
        require(item['entry'] == event['id'] == ref['entry'] and
                item['gate'] == event['gate'] == ref['gate'] and
                item['reading'] == event['reading'] == ref['raw_reading'] and
                item['w'] == float(event['w']) and item['q'] == float(event['q']),
                f'event line {i}')
    require(Counter((r['gate'], r['w']) for r in native) == {('G0', 2): 416, ('G1', 2): 6},
            'recorded weights')
    support = Counter(row['execution_evidence'] for row in links.values())
    require(support == dict(linked_output=79, reported_only=281, unexecuted=54,
                            scoping=7, wrong_statement=1), 'support categories')
    require(Counter(r['raw_reading'] for r in links.values()
                    if r['execution_evidence'] == 'unexecuted') == {'FLAT': 48, 'NOT-RUN': 6},
            'unexecuted labels')
    return count


def routing(data, count):
    cases = index(table(data, REPORT + 'cases.csv'), 'Problem ID')
    roster = index([json.loads(s) for s in data['pool/pool.jsonl'].splitlines()], 'id')
    family = index([json.loads(s) for s in data['pool/clusters.jsonl'].splitlines()], 'id')
    source = index(table(data, 'reports/fw-2026-12-09-r2/cases.tsv'), 'id')
    require(len(cases) == 600 and cases.keys() == roster.keys() == family.keys() == source.keys()
            and set(count) <= cases.keys(), 'case coverage')
    metrics = json.loads(data[REPORT + 'metrics.json'])
    require(metrics['scientific_grade'] is None and metrics['independent_model_comparison'] is False
            and metrics['positions'] == 600, 'unsupported claim')
    matches = Counter()
    misses = 0
    for key, case in cases.items():
        label = family[key]['family']
        require(label == case['Reference family'] == source[key]['family'] and
                int(case['Native readings']) == int(source[key]['events']) == count[key],
                f'case {key}')
        hits = 0
        for arm in ARMS:
            match = int(case[arm + ' route'] == label)
            require(str(match) == case[arm + ' match'], 'routing flag')
            matches[arm] += match
            hits += match
        misses += hits == 0
    require(misses == 92 and matches == dict(Joint=417, Portable=439, Solo=377) and
            all(metrics['routing'][a]['exact_family_matches'] == matches[a] for a in ARMS),
            'routing totals')
    require({k for k, r in cases.items() if r['Finite work'] != 'No new computation'}
            == {'360', '398'}, 'finite scope')
    return matches


def cloud(data):
    totals = Counter()
    for day in range(14, 18):
        date = f'2026-12-{day}'
        rows = json.loads(data[f'ledger/cloud-open-runs/{date}.json'])['rows']
        require(set(index(rows, 'provider')) == {'Workers AI', 'NVIDIA', 'Requesty'}, 'provider')
        for row in rows:
            require(row['date'] == date and row['spend'] == 0 and
                    row['completed'] == row['passed'] + row['held'], 'daily counts')
            for field in ('completed', 'passed', 'held'):
                value = row[field]
                require(type(value) is int and value >= 0, 'invalid count')
                totals[field] += value
        require(totals == dict(completed=48, passed=28, held=20), 'cloud snapshot')
    return totals


def verify(data):
    context_check(data)
    check_profiles(json.loads(data[REPORT + 'finite.json']))
    count = history(data)
    return dict(check='public report consistency only', native_events=sum(count.values()),
                native_ids=len(count), unexecuted=54, routing_matches=routing(data, count),
                finite_profiles=['360', '398'], synthetic_cloud=cloud(data),
                scientific_grade=None, independent_model_comparison=False)


if __name__ == '__main__':
    try:
        print(json.dumps(verify(load()), indent=2))
    except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
        raise SystemExit(f'HOLD: {exc}') from None

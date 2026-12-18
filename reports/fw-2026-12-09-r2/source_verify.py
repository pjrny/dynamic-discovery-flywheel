"""Verify the two public TSV projections against the original 58 immutable Git blobs."""
from hashlib import sha256
import json

# Digest of the sorted path-to-SHA256 object for the 58 original inputs at
# ea91f118396c79199bc4e954ff6f593dbc3d37f8. This module needs no checkout.
PIN = 'd2fd1c72a058dd221b9905231c2c20e662464564cced7efc6f66c3bfa447a7a0'


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _sha(raw):
    return sha256(raw).hexdigest()


def _lines(raw):
    for line, body in enumerate(raw.splitlines(), 1):
        yield line, json.loads(body), _sha(body)


def _match(row, table, index, **fields):
    _require(isinstance(row, dict), 'expected TSV record')
    for key, value in fields.items():
        text = '' if value is None else str(value)
        _require(type(row.get(key)) is str and row[key] == text, f'{table} record {index} field {key}')


def verify(files, cases, events):
    """Check original order, literal values, hashes and links. Ignore additional TSV fields."""
    _require(isinstance(files, dict) and len(files) == 58 and
             all(type(k) is str and type(v) is bytes for k, v in files.items()), 'input set')
    pins = {k: _sha(v) for k, v in files.items()}
    _require(_sha(json.dumps(pins, sort_keys=True, separators=(',', ':')).encode()) == PIN, 'input digest')
    _require(isinstance(cases, list) and len(cases) == 600, 'case count')
    _require(isinstance(events, list) and len(events) == 422, 'event count')

    verdicts = {}
    for name, data in files.items():
        if not name.endswith('-verdicts.jsonl'):
            continue
        for n, row, digest in _lines(data):
            key = row['entry']
            _require(key not in verdicts, 'duplicate verdict')
            verdicts[key] = dict(native_verdict=row['verdict'], verdict_q=row['q'],
                                 verdict_path=name, verdict_line=n, verdict_sha256=digest)

    links = {}
    event_fields = ('date', 'batch', 'gate', 'reading', 'q', 'w', 'prior_mean', 'posture')
    for n, row, digest in _lines(files['pool/results.jsonl']):
        key = row['entry']
        _require(key in verdicts, 'unknown event')
        history = links.setdefault(key, {})
        stage = row['gate']
        _require(stage == ('G0' if not history else 'G1') and stage not in history, 'stage order')
        history[stage] = n
        _match(events[n - 1], 'events', n, id=key, line=n, source_sha256=digest,
               **{field: row[field] for field in event_fields})

    roster = set()
    clusters = [row for _, row, _ in _lines(files['pool/clusters.jsonl'])]
    for n, row, digest in _lines(files['pool/pool.jsonl']):
        key = row['id']
        cl = clusters[n - 1]
        _require(key in verdicts and key not in roster and cl['id'] == key, 'roster identity')
        roster.add(key)
        history = links.get(key, {})
        _match(cases[n - 1], 'cases', n, id=key, pool_line=n, family=cl['family'],
               tier=row['tier'], difficulty=row['difficulty'], evaluator_status=cl['evaluator_status'],
               first_line=history.get('G0'), second_line=history.get('G1'), events=len(history),
               source_sha256=digest, **verdicts[key])
    _require(roster == verdicts.keys() and len(links) == 416, 'coverage')
    return dict(inputs=len(files), cases=len(roster), verdicts=len(verdicts), events=len(events),
                ids_with_events=len(links), ids_without_events=len(roster) - len(links))

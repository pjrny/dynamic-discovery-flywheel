"""Offline ledger diagnostics. No I/O, solver, upload, admission or opening operation."""
from collections import Counter
from math import isfinite
import re

PINS = ('framework', 'pool', 'governance', 'rubric', 'registry', 'axioms',
        'scope', 'stage', 'method', 'evaluator', 'controls', 'budget', 'measure')
COLUMNS = ('pool_id', 'verdict', 'q', 'completeness_tag', 'margin_statistic',
           'margin_threshold', 'evaluator_family', 'framework_version', 'artefact_ref')
FAMILIES = 'ENUM SIEVE ALG OPT SIM SDP DP DESK GRAPHON QEC TDA OTHER'.split()


def digest(value):
    return type(value) is str and bool(re.fullmatch('[a-f0-9]{64}', value)) and len(set(value)) > 1


def conflict(left, right):
    """Compare trusted coordinator commitments. A label is never a digest."""
    return [k for k in PINS if not digest(left.get(k)) or left.get(k) != right.get(k)]


def cell_diff(expected, observed):
    """Compare an aligned rectangle of literal strings with pre-coercion source values."""
    if type(expected) is not list or not expected or type(observed) is not list:
        raise ValueError('rectangle')
    if len(expected) != len(observed) or not expected[0]:
        raise ValueError('rectangle')
    changes = []
    for i, (row, got) in enumerate(zip(expected, observed), 1):
        if (type(row) is not list or type(got) is not list or
                len(row) != len(expected[0]) or len(row) != len(got)):
            raise ValueError('rectangle')
        for j, (a, b) in enumerate(zip(row, got), 1):
            if type(a) is not str:
                raise ValueError('reference must be text')
            if type(b) is not str or a != b:
                changes.append((i, j, 'type' if type(b) is not str else 'value'))
    return changes


def number(x):
    return type(x) in (int, float) and abs(x) <= 2**53-1 and isfinite(x)


def row_issues(row):
    if type(row) is not dict or set(row) not in (set(COLUMNS), set(COLUMNS) | {'run_count'}):
        return ['columns']
    reasons = []
    q, v, tag = row['q'], row['verdict'], row['completeness_tag']
    if any(type(row[k]) is not str or not row[k].strip() for k in
           ('pool_id', 'framework_version', 'artefact_ref')):
        reasons.append('identity')
    if v not in ('CONTINUE', 'PARK', 'RETIRED', 'DESK', 'PRIOR'):
        reasons.append('verdict')
    if row['evaluator_family'] not in FAMILIES:
        reasons.append('family')
    if v == 'DESK':
        if q is not None:
            reasons.append('desk-grade')
        if tag != 'n/a':
            reasons.append('desk-tag')
    elif not number(q) or q not in (0, .25, .5, .8, 1):
        reasons.append('grade')
    if tag not in ('bound', 'sieve', 'sampled', 'n/a'):
        reasons.append('unmapped-tag')
    elif tag == 'n/a' and v not in ('DESK', 'PRIOR'):
        reasons.append('tag-scope')
    x, y = row['margin_statistic'], row['margin_threshold']
    if (x, y) != (None, None):
        if not (number(x) and number(y)):
            reasons.append('incomplete-margin')
        if v == 'DESK' or row['evaluator_family'] in ('ENUM', 'SIEVE', 'ALG', 'DP'):
            reasons.append('margin-scope')
    n = row.get('run_count')
    if 'run_count' in row and (type(n) is not int or not 0 <= n < 2**53):
        reasons.append('count')
    return reasons


def reconcile(roster, returns, exclusions=()):
    """Status of one coordinator-side run. Repeated identical tuples count once."""
    expected, excluded = set(roster), set(exclusions)
    if (not expected or len(expected) != len(roster) or len(excluded) != len(exclusions)
            or not excluded <= expected or not all(type(k) is str and k for k in expected)):
        raise ValueError('roster')
    grouped, retry = {}, 0
    for row in returns:
        if (type(row) is not dict or row.get('pool_id') not in expected - excluded
                or 'columns' in row_issues(row)):
            raise ValueError('unexpected return')
        key = row['pool_id']
        if key in grouped:
            old = grouped[key]
            if old is not None and set(old) == set(row) and all(
                type(old[k]) is type(row[k]) and old[k] == row[k] for k in old):
                retry += 1
            else:
                grouped[key] = None
        else:
            grouped[key] = dict(row)
    issues, checked, desk, grades, conflicts = Counter(), 0, 0, 0, 0
    for row in grouped.values():
        if row is None:
            conflicts += 1
            continue
        why = row_issues(row)
        issues.update(why)
        checked += not why
        desk += row['verdict'] == 'DESK'
        grades += number(row['q']) and row['q'] in (0, .25, .5, .8, 1)
    return dict(roster=len(expected), excluded=len(excluded), returned=len(grouped),
                missing=len(expected-excluded-set(grouped)), conflicting=conflicts,
                retries=retry, format_ok=checked, native_grade_values=grades,
                desk_labels=desk, issues=dict(sorted(issues.items())),
                admission=False, can_open=False, jobs=0)


def review_pair(a, b, receipt):
    """Triage already authorized material. No access to sealed data or protected scores."""
    missing = conflict(a, b)
    if missing:
        return dict(status='hold-context', fields=missing, admission=False)
    required = ('permission', 'precommit', 'separated', 'no_exposure', 'controls_pass',
                'reproduced', 'complete', 'authorized_open', 'matched_input')
    if any(receipt.get(k) is not True for k in required):
        return dict(status='hold-evidence', admission=False)
    return dict(status='review-only', admission=False)

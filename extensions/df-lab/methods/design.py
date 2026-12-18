"""Plan and audit finite comparisons. In-memory only. No dispatch or ledger writes."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import comb
import re

SCHEMA = "finite-method-trials/1"
PINS = frozenset(("case", "group", "statement", "scope", "architecture", "framework",
                  "governance", "taxonomy", "registry", "rubric", "method", "implementation",
                  "evaluator", "controls", "metric", "evidence", "runtime", "protocol"))
PROFILES = frozenset(("assumptions", "axioms"))
COMPLETE = frozenset(("met", "miss"))
STATUSES = COMPLETE | {"control_failed", "disagreement", "missing", "held", "timeout",
                       "throttled", "interrupted", "budget_stop", "withdrawn", "error"}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def pin(obj):
    """Hash an explicit JSON value. Use a separate trusted channel for commit authority."""
    return sha256(_encode(obj).encode("utf-8")).hexdigest()


def _is_pin(value):
    return type(value) is str and re.fullmatch("[0-9a-f]{64}", value) is not None


def _context(ctx):
    _require(type(ctx) is dict and ctx.keys() == PINS | PROFILES, "missing or extra context")
    _require(all(_is_pin(ctx[k]) for k in PINS), "invalid context pin")
    for key in PROFILES:
        p = ctx[key]
        _require(type(p) is dict and len(p) <= 64 and
                 all(_is_pin(k) and _is_pin(v) for k, v in p.items()), "invalid premise profile")


def classify(before, after):
    """Check a one-factor contrast. Unknown, mixed and aliased changes fail closed."""
    _context(before)
    _context(after)
    changed = [k for k in before if before[k] != after[k]]
    _require(len(changed) == 1, "expected one change")
    key = changed[0]
    _require(key in PROFILES | {"scope", "method", "implementation"}, "unmatched context")
    if key in PROFILES:
        a, b = before[key], after[key]
        _require(a.keys() == b.keys() and sum(a[k] != b[k] for k in a) == 1, "one premise only")
    return key


def preregister(stage, pairs, *, excluded_groups, per_arm_ms, baseline_pin=None):
    """Return a canonical immutable plan string. Persist pin(plan) before any run.

    Excluded groups are the trusted exposure inventory supplied by an external coordinator.
    baseline_pin must already commit to the ordered baseline contexts for a regression.
    """
    _require(stage in ("screen", "confirm", "regression"), "unknown stage")
    _require(type(per_arm_ms) is int and 0 < per_arm_ms <= 2**31 - 1, "invalid budget")
    _require(type(pairs) is list and (len(pairs) == 100 if stage == "regression"
                                    else 10 <= len(pairs) <= 40), "cohort size")
    _require(type(excluded_groups) is list and all(_is_pin(x) for x in excluded_groups)
             and len(excluded_groups) == len(set(excluded_groups)), "invalid exclusions")
    seen = set()
    groups = set()
    kinds = set()
    switches = set()
    for pair in pairs:
        _require(type(pair) is list and len(pair) == 2, "pair required")
        a, b = pair
        kind = classify(a, b)
        kinds.add(kind)
        if kind in PROFILES:
            name = next(k for k in a[kind] if a[kind][k] != b[kind][k])
            switches.add((kind, name, a[kind][name], b[kind][name]))
        elif kind in ("method", "implementation"):
            switches.add((kind, a[kind], b[kind]))
        _require(a["case"] not in seen and a["group"] not in groups, "duplicate case or group")
        seen.add(a["case"])
        groups.add(a["group"])
    _require(len(kinds) == 1 and len(switches) <= 1, "mixed contrast")
    kind = next(iter(kinds))
    if stage == "regression":
        _require(kind == "implementation" and baseline_pin == pin([a for a, _ in pairs]),
                 "unmatched baseline")
    else:
        _require(kind != "implementation" and baseline_pin is None, "wrong trial stage")
        _require(not groups.intersection(excluded_groups), "exposed group")
        _require(stage != "confirm" or kind == "method", "different scientific question")
    # A common metric, rules and checker policy are required for one inferential family.
    if kind == "method":
        common = ("architecture", "framework", "governance", "registry", "taxonomy",
                  "rubric", "metric", "protocol", "runtime", "controls", "evaluator", "evidence",
                  "implementation")
        _require(all(len({a[key] for a, _ in pairs}) == 1 for key in common), "mixed family")
    return _encode(dict(schema=SCHEMA, stage=stage, kind=kind, pairs=pairs,
                        excluded_groups=sorted(excluded_groups), per_arm_ms=per_arm_ms,
                        baseline_pin=baseline_pin, primary="predeclared_binary_delivery",
                        sides=["baseline", "candidate"]))


def _open(plan, expected):
    _require(type(plan) is str and pin(plan) == expected, "plan commitment")
    doc = json.loads(plan)
    rebuilt = preregister(doc["stage"], doc["pairs"], excluded_groups=doc["excluded_groups"],
                          per_arm_ms=doc["per_arm_ms"], baseline_pin=doc["baseline_pin"])
    _require(plan == rebuilt, "noncanonical or inconsistent plan")
    return doc


def paired_exact(wins, losses):
    """Two-sided exact paired binary test. No estimate with no discordant groups."""
    _require(all(type(x) is int and 0 <= x <= 100 for x in (wins, losses))
             and wins + losses <= 100, "invalid paired counts")
    n = wins + losses
    if not n:
        return None
    tail = sum(comb(n, j) for j in range(min(wins, losses) + 1))
    return min(Fraction(1), Fraction(2 * tail, 2**n))


def holm_adjust(pvalues):
    """Holm adjustment in input order. Untestable registered hypotheses retain a slot."""
    _require(type(pvalues) is list and 1 <= len(pvalues) <= 1000 and
             all(v is None or (type(v) is Fraction and 0 <= v <= 1) for v in pvalues),
             "expected exact probabilities or missing")
    result = [None] * len(pvalues)
    largest = Fraction(0)
    tested = [i for i, p in enumerate(pvalues) if p is not None]
    for rank, idx in enumerate(sorted(tested, key=lambda i: pvalues[i])):
        largest = max(largest, (len(pvalues) - rank) * pvalues[idx])
        result[idx] = min(Fraction(1), largest)
    return result


class TrialLog:
    """One terminal receipt per side per case. No files or remote calls."""

    def __init__(self, plan, expected_pin):
        self._plan = _open(plan, expected_pin)
        self._pin = expected_pin
        self._slots = {(pair[i]["case"], side): pin(pair[i]) for pair in self._plan["pairs"]
                       for i, side in enumerate(self._plan["sides"])}
        self._rows = {}
        self._evidence = set()

    def record(self, *, case, side, context, status, evidence, value, controls_passed, elapsed_ms):
        """Evidence is the private artifact/stop receipt digest, value the canonical output digest."""
        _require(_is_pin(case) and type(side) is str and (case, side) in self._slots, "unknown slot")
        _require(context == self._slots[case, side], "wrong arm or context")
        _require(type(status) is str and status in STATUSES, "invalid status")
        _require(_is_pin(evidence) and (value is None or _is_pin(value)), "missing or invalid evidence")
        _require(type(elapsed_ms) is int and 0 <= elapsed_ms <= 2**53, "invalid elapsed time")
        _require(type(controls_passed) is bool or controls_passed is None, "control status")
        if status in COMPLETE:
            _require(controls_passed is True and value is not None, "incomplete checked result")
        if status == "control_failed":
            _require(controls_passed is False, "incorrect control label")
        if controls_passed is False:
            _require(status == "control_failed", "preserve failed controls")
        row = dict(plan=self._pin, case=case, side=side, context=context, status=status,
                   evidence=evidence, value=value, controls_passed=controls_passed,
                   elapsed_ms=elapsed_ms, over_budget=elapsed_ms > self._plan["per_arm_ms"],
                   q=None, admitted=False)
        previous = self._rows.get((case, side))
        if previous is not None:
            _require(row == previous, "conflicting retry")
            return False
        _require(evidence not in self._evidence, "dependent receipt")
        self._evidence.add(evidence)
        self._rows[case, side] = row
        return True

    def lines(self):
        """Canonical JSONL snapshot including failures. Caller controls private persistence."""
        return "".join(_encode(row) + "\n" for row in self._rows.values())

    def summary(self):
        plan = self._plan
        missing = len(self._slots) - len(self._rows)
        outcomes = Counter(r["status"] for r in self._rows.values())
        eligible = wins = losses = equal = 0
        for before, _ in plan["pairs"]:
            a, b = (self._rows.get((before["case"], arm)) for arm in plan["sides"])
            if any(not r or r["status"] not in COMPLETE or r["over_budget"] for r in (a, b)):
                continue
            eligible += 1
            equal += int((a["status"], a["value"]) == (b["status"], b["value"]))
            wins += int(a["status"] == "miss" and b["status"] == "met")
            losses += int(a["status"] == "met" and b["status"] == "miss")
        complete = eligible == len(plan["pairs"])
        comparable = plan["kind"] in ("method", "implementation")
        paired = complete and comparable and plan["stage"] != "regression"
        p = paired_exact(wins, losses) if paired and plan["stage"] == "confirm" else None
        regression = (complete and equal == 100) if plan["stage"] == "regression" else None
        return dict(stage=plan["stage"], kind=plan["kind"], scheduled_pairs=len(plan["pairs"]),
                    checked_pairs=eligible, missing_slots=missing, outcomes=dict(outcomes),
                    over_budget=sum(r["over_budget"] for r in self._rows.values()),
                    elapsed_ms=sum(r["elapsed_ms"] for r in self._rows.values()),
                    exact_regression_pass=regression, unmatched_regression_pairs=(
                        eligible - equal if plan["stage"] == "regression" else None),
                    wins=wins if paired else None, losses=losses if paired else None,
                    unadjusted_p=str(p) if p is not None else None, q=None, admitted=False)

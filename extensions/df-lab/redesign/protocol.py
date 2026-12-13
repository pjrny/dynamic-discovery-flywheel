"""Frozen synthetic development, selection and one-way confirmation protocol."""
from hashlib import sha256
from pathlib import Path

from .graph import REGISTRY, RULES, VERSION, check, digest
from .simulation import POLICIES, fixture, simulate

DEVELOP = (
    fixture(1, (1, 2, 1, 2, 2, 8)),
    fixture(11, (2, 3, 1, 2, 1, 6), 2),
    fixture(21, (1, 6, 2, 4, 2, 1), 1),
    fixture(31, (3, 2, 1, 1, 7, 3)),
    fixture(41, (5, 2, 1, 6, 2, 7), 3),
)
CONFIRM = (
    fixture(101, (2, 2, 4, 1, 3, 7), 1),
    fixture(111, (3, 1, 7, 2, 3, 2), 2),
    fixture(121, (2, 8, 4, 2, 1, 2)),
    fixture(131, (1, 2, 2, 1, 3, 9), 3),
)
CAP = 128


def membership(cases):
    return [[c.graph.science, c.graph.costs, c.lane_delay] for c in cases]


def disjoint(a, b):
    seen = set()
    for case in (*a, *b):
        for node in case.graph.nodes:
            if node.kind == "square":
                check(node.argument not in seen, "overlapping inputs")
                seen.add(node.argument)


def plan():
    disjoint(DEVELOP, CONFIRM)
    code = {n: sha256(Path(__file__).with_name(n).read_bytes()).hexdigest()
            for n in ("graph.py", "simulation.py", "protocol.py")}
    contract = {"candidate": VERSION, "rules": RULES, "registry": digest(REGISTRY),
                "method": "sum-of-squares/1", "checks": "two-seats-and-exact-check/1",
                "profile": "integer-inclusive/1", "controls": "premise-and-seven-squared/1",
                "runtime": "two-lanes/1", "code": code,
                "baseline": POLICIES[0], "alternatives": list(POLICIES[1:]), "cap": CAP,
                "dev": digest(membership(DEVELOP)), "confirm": digest(membership(CONFIRM)),
                "selection": "min development total ticks, strict improvement, fixed policy order on ties",
                "confirmation": "identical checked outputs and work, lower total, no slower individual fixture",
                "admission": False}
    return {"contract": contract, "id": digest(contract)}


def compare(cases, policy):
    trials = []
    for case in cases:
        ref, alt = (simulate(case, p, cap=CAP) for p in (POLICIES[0], policy))
        valid = (ref["state"] == alt["state"] == "checked" and
                 ref["science"] == alt["science"] and ref["checked"] == alt["checked"] and
                 ref["work_ticks"] == alt["work_ticks"] and ref["result"] ==
                 sum(n.argument ** 2 for n in case.graph.nodes if n.kind == "square"))
        trials.append({"fixture": case.graph.science, "equal": valid,
                       "work": [ref["work_ticks"], alt["work_ticks"]],
                       "elapsed": [ref["elapsed_ticks"], alt["elapsed_ticks"]],
                       "trace_pins": [digest(ref["events"]), digest(alt["events"])]})
    return {"policy": policy, "trials": trials, "valid": all(t["equal"] for t in trials),
            "ticks_saved": sum(t["elapsed"][0] - t["elapsed"][1] for t in trials)}


def choose(results):
    check(tuple(r["policy"] for r in results) == POLICIES[1:], "missing or reordered candidate")
    if not all(r["valid"] for r in results):
        return None
    best = max(results, key=lambda r: r["ticks_saved"])
    return best["policy"] if best["ticks_saved"] > 0 else None


def passes(report):
    return (report["valid"] and report["ticks_saved"] > 0 and
            all(t["elapsed"][1] <= t["elapsed"][0] for t in report["trials"]))


def evaluate():
    protocol = plan()
    development = [compare(DEVELOP, p) for p in POLICIES[1:]]
    chosen = choose(development)
    decision = digest([protocol["id"], development, chosen])
    # Only this selected policy sees the confirmation comparisons. No tuning path back.
    confirm = compare(CONFIRM, chosen) if chosen else None
    check(plan() == protocol and decision == digest([protocol["id"], development, chosen]), "drift")
    return {"plan": protocol, "development": development, "selection_pin": decision, "selected": chosen,
            "confirmation": confirm, "meets_toy_criterion": bool(confirm and passes(confirm)),
            "synthetic_only": True, "admissions": 0, "policy_changed": False, "grade": None}


def stress():
    """Independent correctness checks. Never used to tune the development decision."""
    for i in range(100):
        costs = tuple(1 + (i * (j + 3) + j * j) % 14 for j in range(6))
        sample = fixture(201 + 6 * i, costs, i % 5)
        for p in POLICIES:
            out = simulate(sample, p)
            total = sum(x * x for x in range(201 + 6 * i, 207 + 6 * i))
            check(out["state"] == "checked" and out["result"] == total, "oracle mismatch")
            check(out["work_ticks"] == 2 * (sum(costs) + 3), "accounting mismatch")
    return {"synthetic_graphs": 100, "schedules": 300, "oracle_and_cost_checks": "pass"}

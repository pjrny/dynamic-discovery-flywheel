"""Criteria required in a separately trusted, current release for closed comparisons."""
from taxonomy import pin,require,valid

PURPOSE="sealed-integer-review/3"
ARMS=("reference","candidate")


def scoped_work(plan):
    # This is a join key for an independently reviewed catalog, never self-approval.
    return pin([PURPOSE,plan["contract"],plan["factor"],plan["arms"],
                pin(plan["inventory"]),pin(plan["cases"])])


def authorize(plan,trust,anchor,grant):
    require(type(grant) is dict and set(grant)=={
        "purpose","contract","revision","criteria","registration","seal","meter_root",
        "authority","scope_reviewer","meter_authority","scope_root","checks_root",
        "approved","status","verified_premises","verified_scripts","verified_controls",
        "isolated_arms","visibility","measurement","reference_policy"
    },"release fields")
    require(type(grant["revision"]) is int and 1<=grant["revision"]<2**53,"invalid revision")
    require(grant["purpose"]==PURPOSE and grant["contract"]==plan["contract"] and
            grant["visibility"]=="post-close-only" and grant["measurement"]=="signed-integer-equality/1"
            and grant["reference_policy"]=="paired-checked-only","scope not approved")
    require(grant["status"]=="current" and all(grant[k] is True for k in
        ("approved","verified_premises","verified_scripts","verified_controls","isolated_arms")),
        "incomplete verification")
    require(grant["registration"]==trust["registration"] and grant["criteria"]==pin(trust)
        and grant["seal"]==anchor["seal"] and grant["scope_root"]==scoped_work(plan)
        and grant["checks_root"]==anchor["checks"] and valid(grant["meter_root"]),
        "release identity drift")
    distinct=[grant[k] for k in ("authority","scope_reviewer","meter_authority")]
    distinct += [plan["arms"][a][k] for a in ARMS for k in ("arm","run","verifier","lineage")]
    from enrollment import known
    require(all(known(x) for x in distinct) and len(set(distinct))==len(distinct),"independence")
    require(not any(row["work"][a][field] in UNKNOWN for row in plan["cases"] if "work" in row for a in ARMS
                for field in ("method","evidence","scope","assumptions","controls","implementation","evaluator")),
            "unknown scientific input")


# Common placeholders are errors. Only an external authority can attest the actual semantics.
UNKNOWN=frozenset(pin(x) for x in [None,"","unverified","unknown","unresolved","scoped-out","unavailable"])

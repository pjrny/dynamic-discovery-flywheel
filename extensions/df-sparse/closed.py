"""Offline coordinator for two committed arms. An opaque commitment is not authority."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

D = Path(__file__).resolve().parent
LAB = D.parent / "df-lab"
for name, expected in (
    ("frameworks", "ee985f9e619c39390b14191c67830b95ceb8f6c64bc50cb1c79ee499d01b090a"),
    ("taxonomy", "57517fb41334d9fcf46af0e3b4ffc7effe9938ef90372330bb9997d83402210c"),
):
    if sha256((LAB / name / "__init__.py").read_bytes()).hexdigest() != expected:
        raise ValueError("unexpected shared lab revision")
sys.path.insert(0, str(LAB))
import frameworks as fw
from taxonomy import valid, require, pin
for name in ("frameworks", "taxonomy"):
    require(Path(sys.modules[name].__file__).resolve() == (LAB/name/"__init__.py").resolve(), "lab import")

import enrollment
require(Path(enrollment.__file__).resolve() == D / "enrollment.py", "registration library")
SCHEMA = "sealed-comparison/0.3.0"
ARMS = ("reference", "candidate")
# Distinct namespace and exact membership. No substitution for native 100/128/191 contracts.
CONTRACT = "offline-cohort-600/2"
LIMIT = 600
STOP = {"timeout", "model_throttle", "ssd_throttle", "failed_control", "withdrawn", "error",
        "no_delivery", "budget_stop", "blocked", "unsupported", "delivery_unknown"}
RECOVERABLE = {"timeout", "model_throttle", "ssd_throttle"}
NO_ATTEMPT = {"blocked", "withdrawn", "budget_stop", "unsupported"}
SLOT = {"case", "context", "state", "attempts", "artifact", "check", "answer"}
MEASURES = ("elapsed_ms", "cpu_ms", "solver_ms")

def shape(value, keys):
    require(type(value) is dict and set(value) == set(keys), "missing or extra field")

def count(value):
    require(type(value) is int and 0 <= value <= 2**53-1, "non-integer cost")
    return value

def pins(*values):
    require(all(valid(x) for x in values), "unknown identity")

def private_commit(case, salt, value):
    """One scoped integer endpoint for this contract. Other measurements need another version."""
    pins(case, salt)
    require(type(value) is int and abs(value) < 2**63, "endpoint is a signed integer")
    return pin([SCHEMA, "integer", case, salt, value])

def register(plan, trusted):
    """Validate a full, externally registered plan before either arm is read."""
    shape(trusted, ("registration", "compatibility", "unexposed", "roster", "contract", "inventory"))
    require(plan.get("contract") == trusted["contract"] == CONTRACT and plan.get("schema") == SCHEMA,
            "wrong contract")
    require(pin(plan) == trusted["registration"], "plan drift")
    shape(plan, ("schema","contract","pool","factor","arms","cases","limits","exposure_log","inventory"))
    shape(plan["arms"], ARMS)
    enrollment.validate_plan(plan, trusted)
    require(plan["factor"] in ("same","model","architecture"), "unknown contrast")
    limits=plan["limits"]
    shape(limits, (*MEASURES,"per_case_ms","shared_case_ms","max_attempts","external_micros","shared","cooldown_ms"))
    require(count(limits["external_micros"]) == 0 and 1 <= count(limits["max_attempts"]) <= 3, "policy")
    require(all(count(limits[k]) > 0 for k in (*MEASURES,"per_case_ms")), "missing limits")
    require(0 < count(limits["shared_case_ms"]) <= 2*limits["per_case_ms"], "per-problem cap")
    shape(limits["shared"],MEASURES)
    require(all(0<count(limits["shared"][k])<=limits[k]*2 for k in MEASURES), "shared ceiling")
    require(count(limits["cooldown_ms"])>0, "cooldown")
    pins(plan["pool"], plan["exposure_log"])
    require(plan["exposure_log"] == trusted["unexposed"], "unverified exposure review")
    identities=set()
    releases=[]
    for name in ARMS:
        arm=plan["arms"][name]
        shape(arm, ("arm","run","lineage","verifier","release"))
        for k in ("arm","run","lineage","verifier"):
            pins(arm[k])
            require(arm[k] not in identities, "shared authority, run or lineage")
            identities.add(arm[k])
        releases.append(fw.binding(arm["release"], trusted["compatibility"]))
    a,b=(plan["arms"][n]["release"] for n in ARMS)
    delta={k for k in a if a[k] != b[k]}
    require(delta == ({"architecture"} if plan["factor"]=="architecture" else set()), "release mismatch")
    cases=plan["cases"]
    require(type(cases) is list and len(cases)==LIMIT, "incomplete cohort")
    seen=set()
    profiles=[]
    model_change=None
    for r in cases:
        if r.get("state") == "excluded":
            profiles.append(None)
            continue
        shape(r, ("case","group","reference_commit","work"))
        pins(r["case"],r["group"])
        if r["reference_commit"] is not None:
            pins(r["reference_commit"])
        require(r["case"] not in seen, "duplicate case")
        seen.add(r["case"])
        shape(r["work"], ARMS)
        x,y=(r["work"][n] for n in ARMS)
        profiles.append([fw.context(releases[i],w) for i,w in enumerate((x,y))])
        require(x["contract"] == pin(CONTRACT) and x["pool"] == plan["pool"] and
                x["budget"] == pin(limits) and x["visibility"] == pin("sealed") and
                x["measurement"] == pin("signed-integer-equality/1"), "unbound work")
        changes={k for k in x if x[k]!=y[k]}
        require(changes == ({"model"} if plan["factor"]=="model" else set()), "mixed work")
        if changes:
            pair=x["model"],y["model"]
            if model_change is None:
                model_change=pair
            require(model_change==pair, "mixed model treatments")
    require(pin([r["case"] for r in cases])==trusted["roster"], "wrong order or membership")
    return profiles

def check_arms(plan, trust, manifests, anchor):
    """No outcome reader is called here. Validate two complete, settled manifests first."""
    profiles=register(plan,trust)
    shape(manifests,ARMS)
    shape(anchor, ("registration","roots","checks","seal"))
    shape(anchor["roots"],ARMS)
    require(anchor["registration"] == trust["registration"],"study mismatch")
    for k in ARMS:
        require(pin(manifests[k])==anchor["roots"][k], "arm commitment")
    pins(anchor["checks"])
    require(anchor["seal"]==pin([SCHEMA,anchor["registration"],anchor["roots"],anchor["checks"]]), "seal")
    totals={}
    references=[r["reference_commit"] for r in plan["cases"] if r.get("reference_commit") is not None]
    unique=set(references)
    shared_case=Counter()
    require(len(unique)==len(references),"repeated target commitment")
    for col,k in enumerate(ARMS):
        m=manifests[k]
        ident=plan["arms"][k]
        shape(m,("registration","arm","run","closed","outstanding","exposed","dependencies","slots"))
        require(m["registration"]==trust["registration"] and ident["run"]==m["run"] and ident["arm"]==m["arm"],"identity")
        require(m["closed"] is True and m["exposed"] is False and count(m["outstanding"])==0
                and m["dependencies"]==[], "open, exposed or dependent arm")
        require(type(m["slots"]) is list and len(m["slots"])==LIMIT, "missing terminal record")
        costs=Counter({tag:0 for tag in MEASURES})
        states=Counter()
        events=Counter()
        for i,slot in enumerate(m["slots"]):
            if profiles[i] is None:
                require(slot == plan["cases"][i], "work on excluded case")
                states["excluded"] += 1
                continue
            shape(slot,SLOT)
            require(slot["case"]==plan["cases"][i]["case"] and slot["context"]==profiles[i][col], "slot mismatch")
            state=slot["state"]
            require(type(state) is str and state in STOP|{"checked"}, "terminal status")
            states[state]+=1
            attempts=slot["attempts"]
            require(type(attempts) is list and len(attempts)<=plan["limits"]["max_attempts"], "attempt count")
            require(attempts or state in NO_ATTEMPT,"missing attempt")
            require(not attempts or state not in NO_ATTEMPT, "no-work status with attempts")
            charge=0
            for j,item in enumerate(attempts):
                shape(item,(*MEASURES,"external_micros","delivery","status","fence","recovery"))
                pins(item["fence"])
                require(item["fence"] not in unique, "missing unique process fence")
                unique.add(item["fence"])
                proof=item["recovery"]
                if j:
                    shape(proof,("prior","fence","wait_ms","remaining_scope","cleared"))
                    prev=attempts[j-1]
                    require(proof["prior"]==prev["delivery"] and proof["fence"]==prev["fence"]
                            and count(proof["wait_ms"])>=plan["limits"]["cooldown_ms"]
                            and proof["cleared"] is True,"uncleared retry")
                    pins(proof["remaining_scope"])
                    require(proof["remaining_scope"] not in unique,"duplicate remainder")
                    unique.add(proof["remaining_scope"])
                else:
                    require(proof is None, "unexpected recovery")
                require(count(item["external_micros"])==0,"spend")
                pins(item["delivery"])
                require(item["delivery"] not in unique, "delivery reused")
                unique.add(item["delivery"])
                flag=item["status"]
                require(type(flag) is str and (flag==state if j+1==len(attempts) else flag in RECOVERABLE),
                        "terminal contradiction or repeated closed work")
                events[flag]+=1
                for dim in MEASURES:
                    costs[dim]+=count(item[dim])
                require(item["elapsed_ms"]>0 and (flag!="checked" or item["solver_ms"]>0),"no metered work")
                charge+=item["elapsed_ms"]
            shared_case[i] += charge
            require(shared_case[i] <= plan["limits"]["shared_case_ms"], "combined problem cap")
            require(charge<=plan["limits"]["per_case_ms"],"case over budget")
            if state == "checked":
                for tag in ("artifact","check","answer"):
                    h=slot[tag]
                    pins(h)
                    require(h not in unique, "receipt or commitment reused")
                    unique.add(h)
            else:
                require(all(slot[tag] is None for tag in ("artifact","check","answer")), "value on held slot")
        require(all(costs[d]<=plan["limits"][d] for d in MEASURES),"arm over budget")
        totals[k]=dict(terminal=dict(states),attempts=dict(events),cost=dict(costs),external_micros=0)
    require(all(sum(totals[k]["cost"][dim] for k in ARMS)<=plan["limits"]["shared"][dim]
                for dim in MEASURES),"shared cap")
    return totals

def compare(plan,trust,manifests,anchor,*,trusted_seal,check_log,trust_hash,grant,
            meter_log,head,read_head,read_case):
    """Only the private coordinator may call this after independently anchored closure."""
    from copy import deepcopy
    import custody
    import meter
    for module in (custody,meter):
        require(Path(module.__file__).resolve()==D/(module.__name__+".py"),"unexpected helper")
    pins(trust_hash,trusted_seal,head)
    live=(plan,trust,manifests,anchor,check_log,grant,meter_log)
    # Validate a private copy. Reject edits to caller-visible inputs during disclosure.
    plan,trust,manifests,anchor,check_log,grant,meter_log=deepcopy(live)
    require(pin(trust)==trust_hash and pin(grant)==head,"untrusted inputs")
    require(anchor.get("seal")==trusted_seal, "missing independent seal")
    totals=check_arms(plan,trust,manifests,anchor)
    require(pin(check_log)==anchor["checks"],"independent checks drift")
    shape(check_log,ARMS)
    slots={k:manifests[k]["slots"] for k in ARMS}
    for k in ARMS:
        arm=plan["arms"][k]
        checks=check_log[k]
        require(type(checks) is list and len(checks)==LIMIT,"check count")
        for row,att in zip(slots[k],checks):
            if row["state"]!="checked":
                require(att is None, "check for incomplete result")
                continue
            shape(att,("context","run","case","delivery","artifact","answer","verifier","control","complete","attested"))
            require(att["verifier"]==arm["verifier"] and att["run"]==arm["run"] and
                    all(att[t]==row[t] for t in ("case","context","artifact","answer")) and
                    att["delivery"]==row["attempts"][-1]["delivery"] and
                    att["control"] is att["complete"] is att["attested"] is True and pin(att)==row["check"],
                    "unverified evidence")
    custody.authorize(plan,trust,anchor,grant)
    accounting=meter.verify(plan,trust,manifests,meter_log,grant["meter_root"])
    stable=pin([plan,trust,manifests,anchor,check_log,grant,meter_log])
    def active():
        require(read_head()==head,"authorization no longer current")
    active()
    require(pin(live)==stable,"caller evidence changed")
    roster = enrollment.validate_plan(plan, trust)
    matches=different=left=right=paired=0
    dependent_groups=Counter()
    repeated=set()
    holds=Counter()
    missing_reference=0
    two_without_target=0
    review=[]
    for i,r in enumerate(plan["cases"]):
        case=r["case"]
        if r.get("state") == "excluded":
            holds["excluded", "excluded"] += 1
            continue
        states=tuple(slots[n][i]["state"] for n in ARMS)
        both=states==("checked","checked")
        available=r["reference_commit"] is not None
        missing_reference+=int(not available)
        if not (both and available):
            two_without_target+=int(both and not available)
            holds[states]+=1
            continue
        active()
        triple=deepcopy(read_case(i))
        active()
        shape(triple,(*ARMS,"expected"))
        values={}
        for name in (*ARMS,"expected"):
            cell=triple[name]
            shape(cell,("case","salt","value"))
            pins(cell["salt"])
            require(cell["case"]==case and cell["salt"] not in repeated,"duplicate salt or wrong case")
            repeated.add(cell["salt"])
            expected=r["reference_commit"] if name=="expected" else slots[name][i]["answer"]
            require(private_commit(case,cell["salt"],cell["value"])==expected,"unsealed value drift")
            values[name]=cell["value"]
        if plan["factor"]=="same":
            two=[]
            for arm in ARMS:
                slot=slots[arm][i]
                identity=plan["arms"][arm]
                two.append(dict(context=slot["context"],run=identity["run"],arm=identity["arm"],
                                artifact=slot["artifact"],complete=True,verified=True,dependencies=[],
                                closed=True,mode="sealed",exposed=False,lineage=identity["lineage"]))
            require(fw.relation(*two,{two[0]["context"]})=="eligible_for_review","relation")
        paired+=1
        dependent_groups[r["group"]]+=1
        a,b=(values[k]==values["expected"] for k in ARMS)
        matches+=int(values["reference"]==values["candidate"])
        different+=int(values["reference"]!=values["candidate"])
        left+=int(a and not b)
        right+=int(b and not a)
        if not (a and b):
            review.append(dict(case=case,reference_exact=a,candidate_exact=b,
                               equal=values["reference"]==values["candidate"]))
    active()
    require(pin(live)==stable,"evidence changed during disclosure")
    return dict(schema=SCHEMA,contract=CONTRACT,seal=trusted_seal,release_head=head,
                inventory=roster["inventory"],enrolled=roster["enrolled"],
                excluded=roster["held"],exclusions=roster["reasons"],
                enrolled_complete=paired==roster["enrolled"],can_dispatch=False,
                opened=paired,meter=accounting,scope="descriptive exact-endpoint check",
                factor=plan["factor"],complete=paired==LIMIT,slots=LIMIT,checked_pairs=paired,
                paired_groups=len(dependent_groups),repeated_groups=sum(n>1 for n in dependent_groups.values()),
                missing_reference=missing_reference,checked_without_reference=two_without_target,
                inference=False,equal_outputs=matches,different_outputs=different,
                reference_only_exact=left,candidate_only_exact=right,both_exact=paired-len(review),
                both_inexact=len(review)-left-right, review=review,
                holds=[dict(reference=k[0],candidate=k[1],count=v) for k,v in sorted(holds.items())],
                costs_and_states=totals,q=None,admit=False,promote=False)

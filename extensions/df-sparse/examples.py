"""Deterministic ledger fixtures only. No model, historical record or solver call."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import closed as c
import custody
import meter
from closed import ARMS, LIMIT, pin, require, fw, SCHEMA, CONTRACT

import enrollment as e


def fake_trust(p):
    return dict(inventory=pin(p["inventory"]), registration=pin(p), roster=pin([r["case"] for r in p["cases"]]),
                compatibility={pin(["compatibility/1",v["release"]]):"tested" for v in p["arms"].values()},
                unexposed=p["exposure_log"], contract=CONTRACT)

# Positions are generated controls. No pool, real problem or solver input is imported.
POSITIONS = (0, 1, 2, 3, 4, 6, 10, 23, 177, 298, 512, 599)
STOPS = {6: "withdrawn", 10: "failed_control", 23: "timeout", 177: "model_throttle",
         298: "ssd_throttle", 512: "delivery_unknown"}
RESUME = {1: "timeout", 2: "ssd_throttle", 599: "model_throttle"}


def proposal(factor="same", selected=POSITIONS, shared=6):
    limits=dict(elapsed_ms=6000,cpu_ms=12000,solver_ms=6000,per_case_ms=4,shared_case_ms=shared,max_attempts=3,external_micros=0,
                shared=dict(elapsed_ms=3000,cpu_ms=5000,solver_ms=3000),cooldown_ms=10)
    arms={}
    for k in ARMS:
        r={tag:pin([tag,"prototype"]) for tag in fw.RELEASE}
        if factor=="architecture":
            r[factor]=pin([factor,k])
        arms[k]=dict(arm=pin(["arm",k]),run=pin(["run",k]),lineage=pin(["lineage",k]),
                     verifier=pin(["verifier",k]),release=r)

    pool=pin("generated controls only")
    rows=[]
    slots=[]
    for i in range(LIMIT):
        case = pin(["demo", i])
        base = dict(case=case, source=pin(["source", i]), receipt=pin(["eligibility", i]))
        if i not in selected:
            slots.append(dict(**base, reason=sorted(e.NO_WORK)[i % len(e.NO_WORK)]))
            rows.append(e.exclusion(slots[-1]))
            continue
        size = 1 if i == 0 else 3 + i % 9
        payload = pin(["generated-input", i])
        evidence = pin(["evidence", i])
        group = pin(["group", i // 2])
        x = {tag:pin(["fixture",tag]) for tag in fw.WORK}
        x.update(contract=pin(CONTRACT), pool=pool, budget=pin(limits),
                 measurement=pin("signed-integer-equality/1"),
                 statement=pin(["statement",i]), visibility=pin("sealed"),
                 coverage=pin([e.NAME, "coverage", payload, size]), evidence=evidence)
        y=dict(x)
        if factor=="model":
            y["model"]=pin("challenger")
        ref = c.private_commit(case,pin(["expected",i]),i)
        work = dict(reference=x, candidate=y)
        rows.append(dict(case=case, group=group, work=work, reference_commit=ref))
        slots.append(dict(**base, statement=x["statement"], evidence=evidence,
                          dependency=pin(["shared observation", i // 2]), group=group,
                          binding=pin(work), payload=payload, reference_commit=ref, units=size))
    return dict(schema=SCHEMA,contract=CONTRACT,limits=limits,arms=arms,pool=pool,
                inventory=e.inventory(pool,slots),factor=factor,exposure_log=pin("invented log"),cases=rows)


def anchor(t, m, checks):
    roots={k:pin(v) for k,v in m.items()}
    return dict(roots=roots,checks=pin(checks),registration=t["registration"],
                seal=pin([SCHEMA,t["registration"],roots,pin(checks)]))

def attempt(k,i,j,status):
    return dict(elapsed_ms=2,solver_ms=2,cpu_ms=3,external_micros=0,delivery=pin([k,i,j]),status=status,
                recovery=None if j==0 else dict(prior=pin([k,i,j-1]),fence=pin([k,i,j-1,"fence"]),
                   wait_ms=10,cleared=True,remaining_scope=pin(["unsettled",k,i,j])),
                fence=pin([k,i,j,"fence"]))


def fixture(factor="same", selected=POSITIONS, shared=6):
    p = proposal(factor, selected, shared)
    t = fake_trust(p)
    profiles = c.register(p,t)
    manifests,checks,values={},{},dict(expected={})
    for i in selected:
        values["expected"][i] = dict(case=p["cases"][i]["case"],salt=pin(["expected",i]),value=i)
    for col,k in enumerate(ARMS):
        arm=p["arms"][k]
        m=dict(registration=t["registration"],arm=arm["arm"],run=arm["run"],closed=True,
               outstanding=0,exposed=False,dependencies=[],slots=[])
        manifests[k],checks[k],values[k]=m,[],{}
        for i,r in enumerate(p["cases"]):
            if i not in selected:
                m["slots"].append(r.copy())
                checks[k].append(None)
                continue
            state=STOPS.get(i,"checked") if col==1 else "checked"
            attempts=[]
            if col==0 and i in RESUME:
                attempts.append(attempt(k,i,0,RESUME[i]))
            if state not in c.NO_ATTEMPT:
                attempts.append(attempt(k,i,len(attempts),state))
            case=r["case"]
            for j in range(1,len(attempts)):
                prev=attempts[j-1]
                attempts[j]["recovery"]["remaining_scope"]=meter.remaining_scope(
                    case,profiles[i][col],prev["delivery"],prev["fence"],j,p["inventory"]["rows"][i]["units"])
            slot=dict(case=case,context=profiles[i][col],state=state,attempts=attempts,
                      artifact=None,answer=None,check=None)
            reveal=att=None
            if state=="checked":
                # One shared error, one win on either side and one discordant double error.
                actual=i + int(i in {3, 1+col}) + (1+col if i==4 else 0)
                salt=pin([k,i,"demo salt"])
                reveal=dict(case=case,salt=salt,value=actual)
                slot["answer"]=c.private_commit(case,salt,actual)
                slot["artifact"]=pin([k,case,"artifact",actual])
                att=dict(case=case,run=m["run"],delivery=attempts[-1]["delivery"],artifact=slot["artifact"],
                         context=slot["context"],answer=slot["answer"],verifier=arm["verifier"],
                         control=True,complete=True,attested=True)
                slot["check"]=pin(att)
            m["slots"].append(slot)
            checks[k].append(att)
            if reveal is not None:
                values[k][i] = reveal
    return p,t,manifests,checks,values

def fake_grant(p,t,a,log):
    return dict(purpose=custody.PURPOSE,contract=CONTRACT,revision=1,
            criteria=pin(t),registration=t["registration"],seal=a["seal"],meter_root=pin(log),
            authority=pin("synthetic custodian"),scope_reviewer=pin("synthetic scope"),
            meter_authority=pin("synthetic meter"),scope_root=custody.scoped_work(p),
            checks_root=a["checks"],approved=True,status="current",verified_premises=True,
            verified_scripts=True,verified_controls=True,isolated_arms=True,visibility="post-close-only",
            measurement="signed-integer-equality/1",reference_policy="paired-checked-only")


def readings(plan, trust, manifests):
    """Produce deterministic synthetic observations independently of the reveal."""
    registration = trust["registration"]
    arms = {}
    clock = 100
    for role in meter.ROLES:
        arm = plan["arms"][role]
        logs = []
        for entry, task, slot in zip(plan["inventory"]["rows"], plan["cases"], manifests[role]["slots"], strict=True):
            if "reason" in entry:
                logs.append(slot.copy())
                continue
            case, context = slot["case"], slot["context"]
            events = []
            cursor = 0
            predecessor = None
            for j, item in enumerate(slot["attempts"]):
                if j:
                    clock += plan["limits"]["cooldown_ms"]
                status = item["status"]
                end, control, value = cursor, None, None
                if status == "checked":
                    end, control, value = entry["units"], True, slot["artifact"]
                elif status in meter.RETRY:
                    end, control = cursor + 1, True
                elif status == "failed_control":
                    control = False
                # The fixture deliberately allows CPU to exceed single-lane wall time.
                rec = dict(request=meter.request(registration, arm["run"], case, context, j, predecessor),
                           fence=item["fence"], terminal=item["delivery"], state=status,
                           worker_terminal=True, actual_result=value, controls=task["work"][role]["controls"],
                           control=control, begin=cursor, end=end, start_ms=clock,
                           stop_ms=clock+2, cpu_ms=3, solver_ms=2, external_micros=0)
                predecessor = rec["checkpoint"] = meter.checkpoint(rec, predecessor)
                events.append(rec)
                cursor, clock = end, rec["stop_ms"]
            logs.append(dict(case=case, context=context, state=slot["state"], attempts=events))
        arms[role] = logs
    return dict(schema=meter.SCHEMA, registration=registration, arms=arms)



def seal(snapshot):
    p, t, m, a = (snapshot[k] for k in ("plan","trust","manifests","check_log"))
    snapshot["anchor"] = anchor(t,m,a)
    snapshot["grant"] = fake_grant(p,t,snapshot["anchor"],snapshot["meter_log"])


def sample(*args, **kwargs):
    p,t,m,h,v=fixture(*args, **kwargs)
    evidence = dict(plan=p, trust=t, manifests=m, check_log=h, meter_log=readings(p,t,m))
    seal(evidence)
    values = {i:{k:v[k][i] for k in (*ARMS, "expected")} for i in v["candidate"]}
    return evidence, values

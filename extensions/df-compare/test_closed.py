"""Deterministic ledger fixtures only. No model, historical record or solver call."""
import sys
from pathlib import Path
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import closed as c
import custody
import meter
from closed import ARMS, LIMIT, pin, require, fw, SCHEMA, CONTRACT

def fake_trust(p):
    return dict(registration=pin(p), roster=pin([r["case"] for r in p["cases"]]),
                compatibility={pin(["compatibility/1",v["release"]]):"tested" for v in p["arms"].values()},
                unexposed=p["exposure_log"], contract=CONTRACT)

def proposal(factor):
    limits=dict(elapsed_ms=6000,cpu_ms=12000,solver_ms=6000,per_case_ms=10,max_attempts=3,external_micros=0,
                shared=dict(elapsed_ms=3000,cpu_ms=5000,solver_ms=3000),cooldown_ms=10)
    arms={}
    for k in ARMS:
        r={tag:pin([tag,"prototype"]) for tag in fw.RELEASE}
        if factor=="architecture":
            r[factor]=pin([factor,k])
        arms[k]=dict(arm=pin(["arm",k]),run=pin(["run",k]),lineage=pin(["lineage",k]),
                     verifier=pin(["verifier",k]),release=r)
    pool=pin("fixture only")
    rows=[]
    for i in range(LIMIT):
        case=pin(["demo",i])
        x={tag:pin(["fixture",tag]) for tag in fw.WORK}
        x.update(contract=pin(CONTRACT),pool=pool,budget=pin(limits),measurement=pin("signed-integer-equality/1"),
                 statement=pin(["statement",i]),visibility=pin("sealed"))
        y=dict(x)
        if factor=="model":
            y["model"]=pin("challenger")
        rows.append(dict(case=case,group=pin(["group",i//2]),work=dict(reference=x,candidate=y),
                         reference_commit=c.private_commit(case,pin(["expected",i]),i)))
    return dict(schema=SCHEMA,contract=CONTRACT,limits=limits,arms=arms,pool=pool,
                factor=factor,exposure_log=pin("invented reviewer log"),cases=rows)

def anchor(t, m, checks):
    roots={k:pin(v) for k,v in m.items()}
    return dict(roots=roots,checks=pin(checks),registration=t["registration"],
                seal=pin([SCHEMA,t["registration"],roots,pin(checks)]))

def attempt(k,i,j,status):
    return dict(elapsed_ms=2,solver_ms=2,cpu_ms=3,external_micros=0,delivery=pin([k,i,j]),status=status,
                recovery=None if j==0 else dict(prior=pin([k,i,j-1]),fence=pin([k,i,j-1,"fence"]),
                   wait_ms=10,cleared=True,remaining_scope=pin(["unsettled",k,i,j])),
                fence=pin([k,i,j,"fence"]))

def fixture(factor="same",interrupt=False):
    p=proposal(factor)
    if interrupt:
        p["cases"][-1]["reference_commit"]=None
    t=fake_trust(p)
    profiles=c.register(p,t)
    manifests,checks,values={},{},dict(expected=[])
    for i,r in enumerate(p["cases"]):
        values["expected"].append(dict(case=r["case"],salt=pin(["expected",i]),value=i) if r["reference_commit"] else None)
    for col,k in enumerate(ARMS):
        arm=p["arms"][k]
        m=dict(registration=t["registration"],arm=arm["arm"],run=arm["run"],closed=True,
               outstanding=0,exposed=False,dependencies=[],slots=[])
        manifests[k],checks[k],values[k]=m,[],[]
        for i,r in enumerate(p["cases"]):
            state="checked"
            if interrupt and col==1 and i<len(c.STOP):
                state=sorted(c.STOP)[i]
            attempts=[]
            if interrupt and col==0 and i<3:
                attempts.append(attempt(k,i,0,sorted(c.RECOVERABLE)[i]))
            if state not in c.NO_ATTEMPT:
                attempts.append(attempt(k,i,len(attempts),state))
            case=r["case"]
            for j in range(1,len(attempts)):
                prev=attempts[j-1]
                attempts[j]["recovery"]["remaining_scope"]=meter.remaining_scope(
                    case,profiles[i][col],prev["delivery"],prev["fence"],j)
            slot=dict(case=case,context=profiles[i][col],state=state,attempts=attempts,
                      artifact=None,answer=None,check=None)
            reveal=att=None
            if state=="checked":
                # One shared error, one win on either side and one discordant double error.
                actual=i + int(i in {3, 4+col}) + (1+col if i==8 else 0)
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
            values[k].append(reveal)
    return p,t,manifests,checks,values

def fake_grant(p,t,a,log):
    return dict(purpose=custody.PURPOSE,contract=CONTRACT,revision=1,
            criteria=pin(t),registration=t["registration"],seal=a["seal"],meter_root=pin(log),
            authority=pin("synthetic custodian"),scope_reviewer=pin("synthetic scope"),
            meter_authority=pin("synthetic meter"),scope_root=custody.scoped_work(p),
            checks_root=a["checks"],approved=True,status="current",verified_premises=True,
            verified_scripts=True,verified_controls=True,isolated_arms=True,visibility="post-close-only",
            measurement="signed-integer-equality/1",reference_policy="paired-checked-only")


def args(b,log=None,lock=None):
    import meter_tests
    p,t,m,h,v=b
    if lock is None:
        lock=anchor(t,m,h)
    if log is None:
        log=meter_tests.fixture(p,t,m)
    g=fake_grant(p,t,lock,log)
    head=pin(g)
    return dict(trusted_seal=lock["seal"],check_log=h,trust_hash=pin(t),grant=g,
                meter_log=log,head=head,read_head=lambda:head,
                read_case=lambda i:{k:v[k][i] for k in (*ARMS,"expected")})


def evaluate(b):
    p,t,m,h,v=b
    a=anchor(t,m,h)
    return c.compare(p,t,m,a,**args(b,lock=a))

def suite():
    sample=fixture()
    p,t,m,h,v=sample
    d=evaluate(sample)
    require(d["complete"] and d["paired_groups"]==300 and d["equal_outputs"]==597 and
            d["different_outputs"]==3 and d["both_inexact"]==2 and d["both_exact"]==596 and
            d["candidate_only_exact"]==d["reference_only_exact"]==1 and len(d["review"])==4, "scoring")
    other=[]
    for k in ("model","architecture"):
        z=evaluate(fixture(k))
        require(z["factor"]==k and z["checked_pairs"]==LIMIT and z["admit"] is False, "treatment")
        other.append(k)
    incomplete=fixture(interrupt=True)
    partial=evaluate(incomplete)
    require(not partial["complete"] and partial["checked_pairs"]==LIMIT-len(c.STOP)-1 and
            partial["missing_reference"]==partial["checked_without_reference"]==1 and
            len(partial["holds"])==len(c.STOP)+1 and
            partial["costs_and_states"]["reference"]["cost"]["elapsed_ms"]==1206, "attrition")
    for status in c.RECOVERABLE:
        require(partial["costs_and_states"]["reference"]["attempts"][status]==1,"retry reason")
    import meter_tests
    logs={id(base):meter_tests.fixture(*base[:3]) for base in [sample,incomplete]}
    denied=[]
    def reject(label,mutate,*,reanchor=True,late=False,base=sample):
        # Deliberately rehash altered local records to test more than digest equality.
        bad=deepcopy(base)
        mutate(*bad)
        bp,bt,bm,bh,bv=bad
        lock=anchor(bt,bm,bh) if reanchor else anchor(t,m,h)
        calls=[]
        def reveal(i):
            calls.append(i)
            return {k:bv[k][i] for k in (*ARMS,"expected")}
        options=args(bad,logs[id(base)],lock)
        options["read_case"]=reveal
        try:
            c.compare(bp,bt,bm,lock,**options)
        except ValueError:
            require(bool(calls)==late,"incorrect disclosure boundary "+label)
            denied.append(label)
        else:
            raise ValueError("accepted "+label)
    def change(label,op,model=False):
        q=deepcopy(p) if not model else proposal("model")
        op(q)
        try:
            c.register(q,fake_trust(q))
        except ValueError:
            denied.append(label)
        else:
            raise ValueError("accepted "+label)
    for field in sorted(fw.RELEASE):
        change("release."+field,lambda q:q["arms"]["candidate"]["release"].update({field:pin("stale")}))
    for field in sorted(fw.WORK):
        change("work."+field,lambda q:q["cases"][-1]["work"]["candidate"].update({field:pin("stale")}))
    for field in ("lineage","run","arm","verifier"):
        change("identity."+field,lambda q:q["arms"]["candidate"].update({field:q["arms"]["reference"][field]}))
    for n in (100,128,191,599):
        change("partial roster "+str(n),lambda q:q.update(cases=q["cases"][:n]))
    change("mixed model",lambda q:q["cases"][-1]["work"]["candidate"].update(model=pin("other")),True)
    change("missing governance",lambda q:q["arms"]["reference"]["release"].pop("governance"))
    change("duplicate member",lambda q:q["cases"][-1].update(case=q["cases"][0]["case"]))
    change("paid plan",lambda q:q["limits"].update(external_micros=1))
    reject("stale registration",lambda p,t,m,h,v:p.update(exposure_log=pin("late")))
    reject("unreviewed release",lambda p,t,m,h,v:t.update(compatibility={}))
    reject("order drift",lambda p,t,m,h,v:t.update(roster=pin("other")))
    reject("missing arm",lambda p,t,m,h,v:m.pop("reference"))
    reject("early reveal",lambda p,t,m,h,v:m["candidate"].update(closed=False))
    reject("outstanding",lambda p,t,m,h,v:m["candidate"].update(outstanding=1))
    reject("string boolean",lambda p,t,m,h,v:m["candidate"].update(closed="true"))
    reject("missing exposure",lambda p,t,m,h,v:m["reference"].pop("exposed"))
    reject("earlier exposure",lambda p,t,m,h,v:m["candidate"].update(exposed=True))
    reject("cooperation",lambda p,t,m,h,v:m["reference"].update(dependencies=[pin("prior")]))
    reject("stale root",lambda p,t,m,h,v:m["reference"]["slots"][0]["attempts"][0].update(cpu_ms=8),reanchor=False)
    reject("missing final slot",lambda p,t,m,h,v:m["candidate"]["slots"].pop())
    reject("duplicate slot",lambda p,t,m,h,v:m["candidate"]["slots"].__setitem__(-1,m["candidate"]["slots"][1]))
    def slot(m):
        return m["candidate"]["slots"][-1]
    reject("duplicate artifact",lambda p,t,m,h,v:slot(m).update(artifact=m["reference"]["slots"][0]["artifact"]))
    reject("repeat closed work",lambda p,t,m,h,v:slot(m)["attempts"].insert(0,attempt("extra",1,1,"checked")))
    reject("lost delivery",lambda p,t,m,h,v:slot(m)["attempts"].insert(0,attempt("extra",1,1,"delivery_unknown")))
    reject("over case limit",lambda p,t,m,h,v:slot(m)["attempts"][0].update(elapsed_ms=11))
    reject("over total",lambda p,t,m,h,v:slot(m)["attempts"][0].update(cpu_ms=12000))
    reject("exceeds shared cap",lambda p,t,m,h,v:slot(m)["attempts"][0].update(cpu_ms=1500))
    reject("zero elapsed",lambda p,t,m,h,v:slot(m)["attempts"][0].update(elapsed_ms=0))
    reject("zero solver",lambda p,t,m,h,v:slot(m)["attempts"][0].update(solver_ms=0))
    reject("no worker fence",lambda p,t,m,h,v:m["candidate"]["slots"][sorted(c.STOP).index("delivery_unknown")]["attempts"][0].update(fence=None),base=incomplete)
    reject("no cooldown",lambda p,t,m,h,v:m["reference"]["slots"][0]["attempts"][1]["recovery"].update(wait_ms=0),base=incomplete)
    reject("stale recovery",lambda p,t,m,h,v:m["reference"]["slots"][0]["attempts"][1]["recovery"].update(fence=pin("stale")),base=incomplete)
    reject("oracle backfill",lambda p,t,m,h,v:p["cases"][-1].update(reference_commit=pin("late reference")),base=incomplete)
    reject("paid",lambda p,t,m,h,v:slot(m)["attempts"][0].update(external_micros=1))
    reject("missing unit",lambda p,t,m,h,v:slot(m)["attempts"][0].pop("solver_ms"))
    reject("bad unit",lambda p,t,m,h,v:slot(m)["attempts"][0].update(elapsed_ms=False))
    reject("terminal missing",lambda p,t,m,h,v:slot(m).update(state="blocked",attempts=[]))
    reject("missing checks",lambda p,t,m,h,v:h["candidate"].pop())
    def attest(field,value):
        def tamper(p,t,m,h,v):
            att=h["candidate"][-1]
            att[field]=value
            slot(m)["check"]=pin(att)
        return tamper
    for field,value in (("control",False),("attested",1),("complete",False),("verifier",pin("wrong")),
                        ("case",pin("other")),("artifact",pin("invented"))):
        reject("false attestation."+field,attest(field,value))
    reject("zero vs false",lambda p,t,m,h,v:v["reference"][0].update(value=False),late=True)
    reject("changed answer",lambda p,t,m,h,v:v["candidate"][-1].update(value=0),late=True)
    reject("changed oracle",lambda p,t,m,h,v:v["expected"][1].update(value=2),late=True)
    reject("changed salt",lambda p,t,m,h,v:v["candidate"][0].update(salt=pin("replacement")),late=True)
    reject("extra disclosure",lambda p,t,m,h,v:v["candidate"][0].update(name="hidden"),late=True)
    return dict(synthetic=True,complete_cases=d["checked_pairs"],paired_groups=d["paired_groups"],
        same_output=d["equal_outputs"],double_error=d["both_inexact"],nonmatching_pairs=d["different_outputs"],
        incomplete_cases=LIMIT-partial["checked_pairs"],single_factor=other,checks=len(denied),rejected=denied)

if __name__=="__main__":
    import json
    print(json.dumps(suite(),sort_keys=True))

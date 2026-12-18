"""Generated software records only. No solver, external service or native case."""
from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parent))
import review
import examples as demo
import enrollment as e
import closed as c
from enrollment import require, pin, wire

PAIR = [0, 1, 2, 3, 4, 599]
TEST = 5


def provision(path, ev, state="current"):
    """Simulated authority for this generated fixture only."""
    with path.open("xb"):
        pass
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE authority(stamp TEXT PRIMARY KEY,state TEXT,report TEXT)")
        db.execute("INSERT INTO authority VALUES (?,?,NULL)", (pin(review.bound(ev)), state))


def state(path):
    with closing(sqlite3.connect(path)) as db:
        return db.execute("SELECT state,report FROM authority").fetchone()


def opening(ev, callback):
    return c.compare(**ev, trusted_seal=ev["anchor"]["seal"], trust_hash=pin(ev["trust"]),
                     head=pin(ev["grant"]), read_head=lambda:pin(ev["grant"]), read_case=callback)


def run():
    passed = []
    def check(name, condition):
        require(condition and name not in passed, name)
        passed.append(name)

    def reject(name, fn):
        try:
            fn()
        except ValueError:
            check(name, True)
            return
        raise AssertionError("missed "+name)

    def planning(name, change, *, rebind=False, new_inventory=True):
        proposed = deepcopy(plan)
        change(proposed)
        if rebind:
            for i in demo.POSITIONS:
                proposed["inventory"]["rows"][i]["binding"] = pin(proposed["cases"][i]["work"])
        trust = demo.fake_trust(proposed)
        if not new_inventory:
            trust["inventory"] = pin(plan["inventory"])
        reject(name, lambda:c.register(proposed, trust))

    def change_work(p, i, field, value, both=False):
        work = p["cases"][i]["work"]
        for role in c.ARMS if both else ("candidate",):
            work[role][field] = value

    ev, cells = demo.sample()
    plan = ev["plan"]
    profiles = c.register(plan, ev["trust"])
    check("noncontiguous coverage", [i for i,r in enumerate(profiles) if r] == list(demo.POSITIONS))
    check("no cells for exclusions or one-sided work", sorted(cells) == PAIR)
    empty = demo.proposal(selected=())["inventory"]
    sealed, blank = e.no_work(empty, pin(empty))
    check("empty intake closes without release", blank["held"] == 600 and blank["enrolled"] == 0
          and blank["opened"] == blank["starts"] == 0 and blank["q"] is None)
    reject("all-held is not a scientific plan", lambda:c.register(demo.proposal(selected=()),
                                                               demo.fake_trust(demo.proposal(selected=()))))
    reject("active rows cannot be collapsed into holds", lambda:e.no_work(plan["inventory"],pin(plan["inventory"])))
    reject("missing administrative position", lambda:e.no_work(empty, pin(empty), dict(sealed, positions=[])))
    reject("stale catalog", lambda:e.no_work(empty, pin(plan["inventory"])))
    reject("duplicate JSON", lambda:e.decode(b'{"a":1,"a":1}'))
    reject("noncanonical input", lambda:e.decode(b'{"a":1 }'))
    reject("foreign pool", lambda:e.inspect(dict(empty,pool=pin("other")),pin(empty)))
    def slot(p,i=TEST):
        return p["inventory"]["rows"][i]
    for field in ("payload","work","group","reference_commit","attempts","q","units","answer"):
        planning("held "+field, lambda p:slot(p).update({field:None}))
    for field in ("case","receipt","source"):
        planning("reused "+field, lambda p:slot(p).update({field:slot(p,0)[field]}))
    planning("short cohort", lambda p:p["inventory"]["rows"].pop())
    planning("invalid reason", lambda p:slot(p).update(reason="checked"))
    planning("changed held reason", lambda p:slot(p).update(reason="desk_only"),new_inventory=False)
    planning("wrong exclusion", lambda p:p["cases"][TEST].update(commitment=pin("other")))
    planning("active replaced with hold", lambda p:p["cases"].__setitem__(0,p["cases"][TEST]))
    planning("shifted trajectory", lambda p:p["cases"].reverse())
    def reverse(p):
        p["cases"].reverse()
        p["inventory"]["rows"].reverse()
    planning("matching permutation with stale inventory",reverse,new_inventory=False)
    planning("invented membership",lambda p:p["cases"][TEST].update(work=p["cases"][0]["work"]))
    for field in ("statement","dependency","payload"):
        planning("split "+field,lambda p:slot(p,3).update({field:slot(p,0)[field]}))
    planning("duplicate evidence",lambda p:slot(p,1).update(evidence=slot(p,0)["evidence"]))
    planning("no reference",lambda p:slot(p,0).update(reference_commit=None))
    planning("boolean units",lambda p:slot(p,0).update(units=True))
    planning("oversize counter",lambda p:slot(p,0).update(units=2**31))
    planning("changed coverage extent",lambda p:slot(p,1).update(units=4_000))
    planning("differing method",lambda p:change_work(p,0,"method",pin("other")),rebind=True)
    planning("matching wrong tasks",lambda p:change_work(p,0,"method",pin("other"),True))
    for field in ("controls","assumptions","axioms","statement","evidence","runtime","model","prompt","guardrails"):
        planning("missing "+field, lambda p:change_work(p,0,field,pin("unknown"),True), rebind=True)
    planning("architecture plus governance",lambda p:p["arms"]["candidate"]["release"].update(
             governance=pin("v-next"),architecture=pin("v-next")))
    planning("same-number conflicting registry",lambda p:p["arms"]["candidate"]["release"].update(
             registry=pin(["different", "1.0.0"])))
    planning("legacy contract",lambda p:p.update(contract="offline-cohort-600/1"))
    planning("zero shared cap",lambda p:p["limits"].update(shared_case_ms=0))
    planning("unverified exposure",lambda p:p.update(exposure_log=pin("unknown")))
    planning("unknown framework",lambda p:p["arms"]["candidate"]["release"].update(framework=pin(None)))
    for factor in ("same","architecture","model"):
        s, v = demo.sample(factor)
        indices = []
        def take(i):
            indices.append(i)
            return v[i]
        r = opening(s,take)
        check(factor+" eligible only", indices == PAIR and r["slots"] == 600 and
              r["enrolled"] == 12 and r["excluded"] == 588 and r["opened"] == 6
              and r["paired_groups"] == 4 and r["repeated_groups"] == 2)
        check(factor+" quality controls", (r["both_exact"],r["both_inexact"],r["reference_only_exact"],
              r["candidate_only_exact"],r["different_outputs"]) == (2,2,1,1,3))
        check(factor+" no release",r["q"] is None and not any(r[k] for k in (
              "inference","admit","promote","complete","enrolled_complete","can_dispatch")))
        check(factor+" accounted",r["meter"] == dict(attempts=26,retries=3,checked=18,partial=6,
              no_delivery=0,delivery_unknown=1,elapsed_ms=52,solver_ms=52,cpu_ms=78,external_micros=0))
    for n in (100, 600):
        dense, values = demo.sample(selected=tuple(range(n)))
        trial = opening(dense, values.__getitem__)
        excluded = sum(i < n for i in demo.STOPS)
        check(f"{n} generated enrollments", trial["enrolled"] == n and trial["excluded"] == 600-n
              and trial["opened"] == n-excluded and trial["enrolled_complete"] is False
              and sum(row["count"] for row in trial["holds"])+trial["opened"] == 600)
        check(f"{n} generated accounting", trial["meter"]["attempts"] == 2*n-1+sum(i<n for i in demo.RESUME)
              and trial["meter"]["checked"] == 2*n-excluded and trial["q"] is None)
    single, lone = demo.sample(selected=(599,))
    solo = opening(single,lone.__getitem__)
    check("one verified pair does not close cohort", solo["enrolled_complete"] and not solo["complete"]
          and solo["opened"] == 1 and solo["excluded"] == 599)
    unpaired, none = demo.sample(selected=(6,))
    check("no read for unmatched case",opening(unpaired,none.__getitem__)["opened"] == 0)
    limited,_ = demo.sample(shared=5)
    def forbid(i):
        raise AssertionError("premature disclosure")
    reject("aggregate per-case ceiling",lambda:opening(limited,forbid))

    def tamper(name, f, *, reseal=True):
        bad = deepcopy(ev)
        f(bad)
        if reseal:
            demo.seal(bad)
        reject(name,lambda:opening(bad,forbid))
    def log(x,i=1):
        return x["meter_log"]["arms"]["reference"][i]
    def terminal(x,i=1):
        return x["manifests"]["reference"]["slots"][i]
    tamper("unregistered charge",lambda x:log(x,TEST).update(attempts=[]))
    tamper("target in excluded meter",lambda x:log(x,TEST).update(reference_commit=pin("invented")))
    tamper("unregistered answer",lambda x:terminal(x,TEST).update(answer=pin(1)))
    tamper("check on excluded slot",lambda x:x["check_log"]["reference"].__setitem__(TEST,{}))
    tamper("missing close",lambda x:x["manifests"]["candidate"].update(closed=False))
    tamper("dependency",lambda x:x["manifests"]["reference"].update(dependencies=[pin(1)]))
    tamper("prior exposure",lambda x:x["manifests"]["reference"].update(exposed=True))
    tamper("residual work",lambda x:x["manifests"]["reference"].update(outstanding=1))
    tamper("bad charge",lambda x:log(x)["attempts"][0].update(cpu_ms=0))
    tamper("paid",lambda x:terminal(x)["attempts"][0].update(external_micros=1))
    tamper("unverified control",lambda x:log(x)["attempts"][0].update(control=False))
    tamper("wrong units",lambda x:log(x)["attempts"][1].update(end=2))
    tamper("repeat checked prefix",lambda x:log(x)["attempts"][1].update(begin=0))
    tamper("uncleared retry",lambda x:terminal(x)["attempts"][1]["recovery"].update(cleared=False))
    tamper("wrong remainder",lambda x:terminal(x)["attempts"][1]["recovery"].update(remaining_scope=pin(0)))
    tamper("sibling substituted",lambda x:terminal(x).update(context=terminal(x,0)["context"]))
    tamper("reused delivery",lambda x:terminal(x)["attempts"][0].update(
           delivery=terminal(x,0)["attempts"][0]["delivery"]))
    tamper("failed evidence authority",lambda x:x["grant"].update(verified_controls=False),reseal=False)
    tamper("overlapping approver",lambda x:x["grant"].update(
           authority=plan["arms"]["reference"]["verifier"]),reseal=False)
    tamper("unsealed grant",lambda x:x["grant"].update(status="draft"),reseal=False)
    reject("changed target",lambda:opening(ev,lambda i:dict(cells[i],expected=dict(cells[i]["expected"],value=9))))
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        db = root/"authority.sqlite"
        provision(db,ev)
        altered = deepcopy(ev)
        altered["plan"]["inventory"]["rows"][TEST]["reason"]="desk_only"
        reject("stale registration",lambda:review.review_once(altered,db,forbid))
        check("stale request no consumption",state(db)==("current",None))
        folder = root/"test"
        folder.mkdir()
        (folder/"snapshot.json").write_bytes(wire(ev))
        for i, v in cells.items():
            (folder/("slot-%04d.json"%i)).write_bytes(wire(v))
        # All other files are missing. Any extra access fails.
        (folder/"slot-0005.json").write_bytes(b"forbidden")
        result = review.cli("compare",folder,db)
        check("selective local read",state(db)==("spent",pin(result)) and result["opened"]==6)
        reject("duplicate opening",lambda:review.review_once(ev,db,forbid))
        for flag in ("revoked","reserved"):
            path = root/(flag+".sqlite")
            provision(path,ev,flag)
            reject(flag,lambda:review.review_once(ev,path,forbid))
        failed = root/"interrupted.sqlite"
        provision(failed,ev)
        reject("corrupt cell",lambda:review.review_once(ev,failed,lambda i:{"case":pin(1)}))
        check("incomplete opening stays reserved",state(failed)==("reserved",None))
        reject("silent retry",lambda:review.review_once(ev,failed,forbid))
        inv = folder/"empty.json"
        inv.write_bytes(wire(empty))
        check("metadata only", review.cli("empty",inv,pin(empty)) == blank)
        reject("no authority inside bundle",lambda:review.cli("compare",folder,inv))
    return dict(schema=c.SCHEMA,contract=c.CONTRACT,fixture="generated",tests=passed,passed=len(passed),
                summary=result,actual_starts=0,external_spend_usd=0)


if __name__ == "__main__":
    print(json.dumps(run(),sort_keys=True))

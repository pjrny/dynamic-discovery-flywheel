"""Generated closure, selective read and withdrawal tests. Only synthetic records."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import closed
import test_closed as demo
import compare_offline as cli
from closed import require,pin,ARMS,LIMIT


def sealed(b,**kwargs):
    plan,trust,manifests,checks,values=b
    return closed.compare(plan,trust,manifests,demo.anchor(trust,manifests,checks),**kwargs)


def withheld(b):
    _,_,manifests,checks,_=b
    for key in ARMS:
        for i,s in enumerate(manifests[key]["slots"]):
            s.update(state="unsupported",attempts=[],artifact=None,answer=None,check=None)
            checks[key][i]=None


def suite():
    checks=[]
    def check(name,ok):
        require(ok,name)
        checks.append(name)
    b=demo.fixture(interrupt=True)
    opts=demo.args(b)
    eligible=list(range(len(closed.STOP),LIMIT-1))
    def controlled(sample,options,allowed):
        asked=[]
        def guarded(i):
            require(i in allowed and i not in asked,"out of scope")
            asked.append(i)
            return options["read_case"](i)
        report=sealed(sample,**dict(options,read_case=guarded))
        require(asked==allowed,"wrong reader scope")
        return report

    first=controlled(b,opts,eligible)
    check("paired only",first["opened"]==first["checked_pairs"]==len(eligible)==588)
    check("missing target withheld",first["checked_without_reference"]==1)
    check("not scored",first["q"] is None and not any(first[k] for k in ("complete","admit","promote","inference")))
    copy=deepcopy(b)
    withheld(copy)
    empty=controlled(copy,demo.args(copy),[])
    check("no reads for two held arms",empty["opened"]==0 and not empty["complete"])
    p,t,m,h,v=deepcopy(b)
    v["expected"][-1]=dict(case="untrusted")
    v["reference"][0]=dict(extra="malformed")
    clone=(p,t,m,h,v)
    controlled(clone,demo.args(clone),eligible)
    check("no access to malformed unpaired values",True)

    def denied(label,mutate,expected=0,*,resign=False,reanchor=False):
        sample=deepcopy(b)
        o=demo.args(sample,log=deepcopy(opts["meter_log"]))
        mutate(sample,o)
        if reanchor:
            z=demo.anchor(sample[1],sample[2],sample[3])
            o["trusted_seal"]=z["seal"]
            o["grant"]["seal"]=z["seal"]
            o["grant"]["checks_root"]=z["checks"]
        if resign or reanchor:
            o["head"]=pin(o["grant"])
            o["read_head"]=lambda:o["head"]
        calls=[]
        orig=o["read_case"]
        def record(i):
            calls.append(i)
            return orig(i)
        try:
            sealed(sample,**dict(o,read_case=record))
        except ValueError:
            check(label,calls==eligible[:expected])
        else:
            raise AssertionError(label)

    denied("superseded digest",lambda s,o:o.update(read_head=lambda:pin("new")))
    denied("revoked reader",lambda s,o:o.update(read_head=lambda:None))
    denied("unknown criteria",lambda s,o:o.update(trust_hash=pin("unreviewed")))
    denied("stale meter root",lambda s,o:o["grant"].update(meter_root=pin("other")),resign=True)
    denied("authority mismatch",lambda s,o:o["grant"].update(revision=2))
    for name,value in [("status","withdrawn"),("reference_policy","all"),("visibility","cooperative"),
            ("verified_scripts",False),("verified_premises",False),("verified_controls",0),
            ("isolated_arms",False),("approved",1),("revision",True),("scope_root",pin("other")),
            ("purpose","regression-only"),("measurement","classification")]:
        denied("reject "+name,lambda s,o:o["grant"].update({name:value}),resign=True)
    denied("verifier owns release",lambda s,o:o["grant"].update(
            authority=s[0]["arms"]["reference"]["verifier"]),resign=True)
    denied("sibling meter alias",lambda s,o:o["grant"].update(
            meter_authority=o["grant"]["scope_reviewer"]),resign=True)
    denied("in-budget time drift",lambda s,o:s[2]["candidate"]["slots"][-1]["attempts"][0].update(cpu_ms=1),
           reanchor=True)

    def alias(s,o):
        slot=s[2]["candidate"]["slots"][33]
        att=s[3]["candidate"][33]
        slot["answer"]=att["answer"]=s[0]["cases"][33]["reference_commit"]
        slot["check"]=pin(att)
    denied("reference commitment reused",alias,reanchor=True)

    def withdrawal(s,o):
        active=[o["head"]]
        inner=o["read_case"]
        def reader(i):
            answer=inner(i)
            active[0]=pin("withdrawn")
            return answer
        o.update(read_head=lambda:active[0],read_case=reader)
    denied("withdrawal during read",withdrawal,1)

    def change(s,o):
        inner=o["read_case"]
        def reader(i):
            answer=inner(i)
            if i==eligible[-1]:
                s[2]["reference"]["exposed"]=True
            return answer
        o["read_case"]=reader
    denied("evidence changed while open",change,len(eligible))

    # A plan can be internally consistent while using an unresolved method.
    plan,trust,manifests,logs,values=deepcopy(b)
    for name in ARMS:
        plan["cases"][0]["work"][name]["method"]=pin("unknown")
    trust=demo.fake_trust(plan)
    policy=demo.fake_grant(plan,trust,demo.anchor(trust,manifests,logs),opts["meter_log"])
    import custody
    try:
        custody.authorize(plan,trust,demo.anchor(trust,manifests,logs),policy)
    except ValueError:
        check("unknown method rejected despite matched hashes",True)
    else:
        raise AssertionError("unknown method")

    # One checked pair. No omnibus file, no unpaired files, no reader over scans.
    tiny=deepcopy(b)
    withheld(tiny)
    i=eligible[0]
    for role in ARMS:
        tiny[2][role]["slots"][i]=deepcopy(b[2][role]["slots"][i])
        tiny[3][role][i]=deepcopy(b[3][role][i])
    p,t,m,h,v=tiny
    options=demo.args(tiny)
    lock=demo.anchor(t,m,h)
    with TemporaryDirectory() as tmp:
        root=Path(tmp)/"custody"
        root.mkdir()
        head=Path(tmp)/"authority"
        head.write_bytes(options["head"].encode())
        def store(name,data):
            (root/(name+".json")).write_bytes(json.dumps(data,separators=(",",":")).encode())
        for key,data in dict(plan=p,trust=t,manifests=m,checks=h,anchor=lock,grant=options["grant"],
                             meter=options["meter_log"]).items():
            store(key,data)
        slot="slot-%04d"%i
        store(slot,options["read_case"](i))
        call=(root,pin(t),lock["seal"],options["head"])
        check("one case via file interface",cli.review(*call,head)["checked_pairs"]==1)
        def blocked(name,where):
            try:
                cli.review(*call,where)
            except (OSError,ValueError):
                checks.append(name)
            else:
                raise AssertionError(name)
        inside=root/"authority"
        inside.write_bytes(head.read_bytes())
        blocked("reject evidence-local head",inside)
        (root/(slot+".json")).unlink()
        store("values",v)
        blocked("no bulk fallback",head)
        head.write_bytes(pin("revoked").encode())
        blocked("retired file authority",head)
        head.write_bytes(options["head"].encode())
        (root/(slot+".json")).write_bytes(b'{"a":0,"a":1}')
        blocked("duplicate JSON keys",head)
        (root/(slot+".json")).write_bytes(b'{"a":0.0}')
        blocked("floating point values",head)
    return dict(synthetic=True,checks=len(checks),names=checks,paired=first["checked_pairs"],
                held_reads=0,admit=False)


if __name__=="__main__":
    print(json.dumps(suite(),sort_keys=True))

"""Fault injection with generated journal records. No subprocess or benchmark data."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
from threading import Barrier

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from samples import Book, State, need, pin, wire, fixture, claim, ack, answer


def tests():
    passed=[]
    def yes(ok, label):
        need(ok,label)
        passed.append(label)
    def fail(label,fn,*args):
        try:
            fn(*args)
        except ValueError:
            passed.append(label)
        else:
            raise ValueError("unexpected acceptance "+label)
    def done(s,t,now,end,status="checked",control=True):
        rows=[dict(value=n) for n in range(s.open[t]["begin"],end)]
        return answer(s,t,now,rows,status,pin(["closed",t]),1,1 if rows else 0,control)
    def settle(s,d):
        s.apply(d)
        return s.apply(ack(d,d["at"]))
    def blocked(label,s,item):
        fail(label,deepcopy(s).apply,item)
    plan,_=fixture((4,4,4,4,4))
    for k in ("units","boundaries"):
        p=deepcopy(plan)
        p["streams"][-1][k][-1]=p["streams"][0][k][0]
        fail("reused "+k,State,p)
    for k,v in (("max_attempts",4),("cooldown_ms",0),("per_case_ms",True)):
        fail(k,State,dict(plan,**{k:v}))
    st=State(plan)
    c=claim(st,0,0)
    t=st.apply(c)
    blocked("busy",st,c)
    d=done(st,t,2,2,"timeout")
    blocked("bad control",st,dict(d,controls=pin("different")))
    blocked("unchecked prefix",st,dict(d,controls=None))
    blocked("control failed with result",st,dict(d,controls=None,status="failed_control"))
    blocked("short final answer",st,dict(d,status="checked"))
    blocked("negative time",st,dict(d,cpu_ms=-1))
    blocked("solver exceeds wall",st,dict(d,solver_ms=3))
    blocked("boolean cpu",st,dict(d,cpu_ms=True))
    blocked("output leakage",st,dict(d,grade=1))
    blocked("unknown status",st,dict(d,status="flat"))
    for k in ("ordinal","unit","before","after","verification","output"):
        forged=deepcopy(d)
        forged["results"][1][k]=0 if k=="ordinal" else pin("changed")
        blocked("wrong "+k,st,forged)
    st.apply(d)
    blocked("cannot acknowledge another receipt",st,dict(ack(d,3),receipt=pin("other")))
    blocked("cannot start a second pending response",st,claim(st,0,10))
    st.apply(ack(d,3))
    blocked("no time reversal",st,claim(st,1,2))
    blocked("early retry",st,claim(st,0,21,True))
    blocked("no clearance",st,claim(st,0,22))
    next_claim=claim(st,0,22,True)
    blocked("old prefix",st,dict(next_claim,begin=0))
    blocked("wrong next state",st,dict(next_claim,boundary=c["boundary"]))
    blocked("wrong suffix",st,dict(next_claim,suffix=c["suffix"]))
    t2=st.apply(next_claim)
    d2=done(st,t2,24,4)
    blocked("worker fence reuse",st,dict(d2,fence=d["fence"]))
    blocked("worker terminal reuse",st,dict(d2,terminal=d["terminal"]))
    yes(settle(st,d2)=="checked" and len(st.slots[c["case"]]["accepted"])==4,"continuous checked prefix")
    blocked("completed case",st,claim(st,0,99,True))
    for status in ("ssd_throttle","model_throttle"):
        s=State(plan)
        token=s.apply(claim(s,0,0))
        early=done(s,token,0,0,status,False)
        settle(s,early)
        yes(s.used["elapsed_ms"]==1,status+" startup charge")
        blocked(status+" lane paused",s,claim(s,1,50))
        restore=dict(op="restore",ticket=token,at=19,receipt=pin(early),health=pin("health"))
        blocked(status+" early restore",s,restore)
        blocked(status+" wrong health",s,dict(restore,at=20,health=None))
        blocked(status+" wrong source",s,dict(restore,at=20,receipt=pin("bad")))
        s.apply(dict(restore,at=20))
        blocked(status+" repeated lift",s,dict(restore,at=20))
        tok=s.apply(claim(s,0,21,True))
        yes(settle(s,done(s,tok,24,4))=="checked",status+" reconnect")
    s=State(plan)
    for k in range(3):
        token=s.apply(claim(s,0,30*k,k>0))
        status=settle(s,done(s,token,30*k+1,k+1,"timeout"))
    yes(status=="deferred" and len(s.slots[c["case"]]["accepted"])==3,"persistent partial")
    blocked("attempt limit",s,claim(s,0,100,True))
    yes(bool(s.apply(claim(s,1,100))),"unrelated case still eligible")
    for cause in ("error","failed_control","withdrawn"):
        s=State(plan)
        token=s.apply(claim(s,0,0))
        settle(s,done(s,token,5,0,cause,False))
        blocked(cause+" cannot retry",s,claim(s,0,100,True))
    s=State(plan)
    t=s.apply(c)
    blocked("late unsettled worker",s,claim(s,1,3001))
    s.apply(dict(op="unknown",ticket=t,at=1))
    blocked("unknown not retryable",s,claim(s,0,100,True))
    blocked("unknown across deadline",s,claim(s,1,3000))
    yes(s.meter()["reserved"]["elapsed_ms"]==3000,"keep outstanding charge")
    second=s.apply(claim(s,1,5))
    d=done(s,t,7,4)
    yes(settle(s,d)=="checked","late verified delivery")
    s.apply(dict(op="withdraw",at=10,case=plan["streams"][1]["case"]))
    yes(settle(s,done(s,second,11,4))=="withdrawn" and not s.slots[plan["streams"][1]["case"]]["accepted"],
        "withdrawal charges but suppresses late output")
    s=State(plan)
    t=s.apply(c)
    late=done(s,t,4000,4)
    s.apply(late)
    yes(s.meter()["reserved"]["elapsed_ms"]==4000,"stage overrun")
    blocked("no dispatch during overrun",s,claim(s,1,4000))
    yes(s.apply(ack(late,4001))=="overrun" and s.used["elapsed_ms"]==4000,"actual overrun retained")
    blocked("post-overrun stop",s,claim(s,1,4002))
    s=State(plan)
    t=s.apply(c)
    delivered=done(s,t,10,4)
    s.apply(delivered)
    yes(bool(s.apply(claim(s,1,5000))),"terminal on time despite late ack")
    s.apply(ack(delivered,5001))
    yes(s.used["elapsed_ms"]==10,"charge ends at terminal")
    for axis in ("elapsed_ms","cpu_ms","solver_ms"):
        demo=deepcopy(plan)
        demo["reserve"]["solver_ms"]=1000
        if axis=="elapsed_ms":
            demo["budgets"]["solver_ms"]=3000
        demo["budgets"][axis]=2*demo["reserve"][axis]-1
        s=State(demo)
        s.apply(c)
        blocked("inflight "+axis,s,claim(s,1,1))
    s=State(dict(plan,per_case_ms=3000))
    t=s.apply(c)
    settle(s,done(s,t,10,2,"timeout"))
    blocked("per-case reservation",s,claim(s,0,31,True))
    # Lost updates, stale anchors, duplicated returns and concurrency on disk.
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/"test.db"
        root=pin(plan)
        b=Book(path,plan,root,True)
        intent=b.intent(root,c)
        other=b.intent(root,claim(State(plan),1,0))
        yes(b.resolve(intent,pin(intent))==("uncommitted",root),"intent before commit")
        gate=Barrier(2)
        def reserve(_):
            try:
                local=Book(path,plan,root)
                gate.wait(timeout=3)
                return local.change(root,c)
            except ValueError:
                return None
        with ThreadPoolExecutor(2) as pool:
            wins=[x for x in pool.map(reserve,[0,1]) if x]
        yes(len(wins)==1,"one simultaneous claim wins")
        h,t=wins[0]
        yes(b.resolve(intent,pin(intent))==("committed",h),"intent after commit")
        fail("stale writer",b.change,root,c)
        fail("different pending transition",b.resolve,other,pin(other))
        fail("external anchor drift",b.resolve,intent,pin(other))
        fail("multiple trusted heads",b.read,(h,root))
        fail("different plan",Book,path,dict(plan,release=pin("stale")),root)
        for key in ("context","controls","case"):
            p=deepcopy(plan)
            p["streams"][0][key]=pin("different")
            fail("stale "+key, Book(path,p,pin(p)).read,h)
        sealed=done(b.read(h),t,1,4)
        h,_=b.change(h,sealed)
        yes(b.change(h,sealed)==(h,"duplicate"),"staged replay")
        fail("conflicting identical ticket",b.change,h,dict(sealed,cpu_ms=2))
        h,_=b.change(h,ack(sealed,2))
        yes(b.change(h,ack(sealed,2))==(h,"duplicate") and b.read(h).used["cpu_ms"]==1,"charge once")
        with b.connection() as db:
            db.execute("DELETE FROM events WHERE n=3")
        fail("truncated journal",b.read,h)
        with b.connection() as db:
            db.execute("UPDATE events SET payload=? WHERE n=2",(wire(dict(sealed,at=3)),))
        fail("altered database",b.read,h)
    # Stress only the pure event reducer. Roster values and measurements are generated.
    large,_=fixture((4,)*600)
    big=State(large)
    for i in range(600):
        t=big.apply(claim(big,i,10*i))
        settle(big,done(big,t,10*i+3,4))
    yes(big.sequence==1800 and big.used["elapsed_ms"]==1800 and
        sum(len(s["accepted"]) for s in big.slots.values())==2400 and not big.open,"600 generated slots")
    yes(len(set(passed))==len(passed),"unique labels")
    return passed


if __name__=="__main__":
    print(json.dumps(dict(kind="generated",passed=len(tests()),slots=600,admissions=0,scientific_q=None)))

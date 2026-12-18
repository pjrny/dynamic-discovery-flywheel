"""Generated examples only. These tags, timings and proofs do not authorize a worker."""
from resume import Book, State, SCHEMA, need, pin, wire

RULE = pin("generated profile")
PROGRAM = pin("generated program")
RUNTIME = pin("generated runtime")
CHECKER = pin("generated checker")
CHECKS = pin("generated controls")


def generated(i,count):
    boundaries = [pin(["stream",i,0])]
    inputs=[]
    for k in range(count):
        data = bytes.fromhex(boundaries[-1])
        bitlist=[byte%2 for byte in data[:11]]
        value=dict(tag=pin(["opaque",i,k])[:48],op="example",value=bitlist)
        inputs.append(value)
        boundaries.append(pin([boundaries[-1],pin(value),k+1]))
    return inputs,boundaries


def fixture(lengths=(6,4)):
    data = []
    streams = []
    for i,n in enumerate(lengths):
        rows, states = generated(i,n)
        data.append(rows)
        streams.append(dict(case=pin(["case",i]),context=pin([RULE,"synthetic-unit",i]),controls=CHECKS,
                            units=[pin(x) for x in rows],boundaries=states))
    plan=dict(schema=SCHEMA,window=pin(["software-recovery",1]),release=pin([PROGRAM,RULE,RUNTIME]),
              checker=CHECKER,budgets=dict(elapsed_ms=12000,cpu_ms=12000,solver_ms=12000),
              reserve=dict(elapsed_ms=3000,cpu_ms=3000,solver_ms=3000),per_case_ms=9000,
              cooldown_ms=20,max_attempts=3,streams=streams)
    return plan,data


def claim(state,index,at,clear=False):
    j = state.plan["streams"][index]
    case = j["case"]
    s = state.slots[case]
    n = len(s["accepted"])
    proof = pin([state.root,case,s["state"],s["last"],n,"cleared"]) if clear else None
    return dict(op="claim",at=at,case=case,begin=n,boundary=j["boundaries"][n],
                suffix=pin(j["units"][n:]),recovered=proof)


def answer(state,token,at,results,status,terminal,cpu,solver,controlled=True):
    job = state.open[token]
    j = state.jobs[job["case"]]
    rows=[]
    for k,output in enumerate(results, job["begin"]):
        unit=j["units"][k]
        before,after=j["boundaries"][k:k+2]
        digest=pin(output)
        key=[state.root,token,state.plan["checker"],j["controls"],k,unit,before,after,digest]
        rows.append(dict(ordinal=k,unit=unit,before=before,after=after,output=digest,verification=pin(key)))
    return dict(op="terminal",ticket=token,at=at,status=status,terminal=terminal,
                fence=pin(["terminal-observed",token,terminal]),controls=j["controls"] if controlled else None,
                cpu_ms=cpu,solver_ms=solver,results=rows)


def ack(item,now):
    return dict(op="ack",ticket=item["ticket"],receipt=pin(item),at=now)

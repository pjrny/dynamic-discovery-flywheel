"""Local append-only recovery for precommitted streams of finite, independently checkable units.

Single trusted controller. An authority supplies the plan, expected head, monotonic
clock, release decisions, terminal observations and checker. No execution or grade API.
"""
from contextlib import closing, contextmanager
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3

SCHEMA = "checked-prefix/1"
AXES = ("elapsed_ms", "cpu_ms", "solver_ms")
RETRY = {"timeout", "model_throttle", "ssd_throttle"}
FINAL = {"checked", "failed_control", "error", "withdrawn"}


def wire(x):
    return json.dumps(x, allow_nan=False, separators=(",",":"), sort_keys=True).encode("ascii")


def pin(x):
    return sha256(wire(x)).hexdigest()


def need(test, why):
    if not test:
        raise ValueError(why)


def load(data):
    obj = json.loads(data)
    need(type(data) is bytes and wire(obj) == data, "noncanonical")
    return obj


def fields(x, names):
    need(type(x) is dict and x.keys() == set(names.split()), "unexpected fields")


def valid(v):
    return type(v) is str and re.fullmatch("[0-9a-f]{64}", v) and v != "0"*64


def natural(n, least=0):
    need(type(n) is int and least <= n < 2**53, "invalid quantity")
    return n


def axes(obj):
    need(type(obj) is dict and set(obj)==set(AXES), "meter")
    for k in AXES:
        natural(obj[k], 1)
    need(obj["solver_ms"] <= obj["elapsed_ms"], "single-lane solver time")


def shape(plan):
    fields(plan, "schema window release checker budgets reserve per_case_ms cooldown_ms max_attempts streams")
    need(plan["schema"] == SCHEMA and all(valid(plan[k]) for k in ("window","release","checker")), "binding")
    axes(plan["budgets"])
    axes(plan["reserve"])
    natural(plan["per_case_ms"],1)
    natural(plan["cooldown_ms"],1)
    need(natural(plan["max_attempts"],1) <= 3, "attempt limit")
    jobs = plan["streams"]
    need(type(jobs) is list and 1 <= len(jobs) <= 600, "stream count")
    seen = set()
    for j in jobs:
        fields(j, "case context controls units boundaries")
        need(all(valid(j[k]) for k in ("case","context","controls")) and j["case"] not in seen, "case")
        seen.add(j["case"])
        u, b = j["units"], j["boundaries"]
        need(type(u) is list and type(b) is list and 1 <= len(u) <= 4096 and len(b) == len(u)+1,
             "boundary count")
        for item in u+b:
            need(valid(item) and item not in seen, "duplicate unit or boundary")
            seen.add(item)


class State:
    """Fold only a validated history. All charged and reserved values are per fixed window."""
    def __init__(self, plan):
        shape(plan)
        self.plan = plan
        self.head = self.root = pin(plan)
        self.time = self.sequence = 0
        self.used = dict.fromkeys(AXES, 0)
        self.overrun = False
        self.jobs = {j["case"]:j for j in plan["streams"]}
        self.slots = {i:dict(state="pending", accepted=[], attempts=0, charge=0, ticket=None,
                             withdrawn=False, last=None, stop=None) for i in self.jobs}
        self.open = {}
        self.returns = {}
        self.proofs = set()
        self.pause = {}

    def meter(self):
        reserved = dict.fromkeys(AXES,0)
        for opened in self.open.values():
            actual = (opened["staged"]["cost"] if opened["staged"] else
                      {"elapsed_ms": self.time-opened["start"],"cpu_ms":0,"solver_ms":0})
            for a in AXES:
                reserved[a] += max(self.plan["reserve"][a],actual[a])
        available = {a:self.plan["budgets"][a]-self.used[a]-reserved[a] for a in AXES}
        return dict(used=self.used, reserved=reserved, available=available, external_micros=0)

    def report(self):
        def row(i, s):
            pos = len(s["accepted"])
            j = self.jobs[i]
            return dict(**s, boundary=j["boundaries"][pos], remaining=j["units"][pos:],
                        scientific_q=None, admitted=False)
        return dict(head=self.head, events=self.sequence, meter=self.meter(), overrun=self.overrun,
                    pauses=self.pause,
                    cases={i:row(i,s) for i,s in self.slots.items()})

    def claim(self, item, now):
        fields(item, "op at case begin boundary suffix recovered")
        need(not self.pause, "resource cooldown")
        need(all(x["staged"] or now-x["start"] < self.plan["reserve"]["elapsed_ms"]
                 for x in self.open.values()), "unsettled reservation deadline")
        case = item["case"]
        need(valid(case) and case in self.jobs, "unknown case")
        j, s = self.jobs[case], self.slots[case]
        need(not self.overrun and not s["withdrawn"] and s["state"] in (RETRY|{"pending"}), "not open")
        n = natural(item["begin"])
        need(n == len(s["accepted"]) < len(j["units"]) and item["boundary"] == j["boundaries"][n]
             and item["suffix"] == pin(j["units"][n:]), "wrong remainder")
        if s["attempts"]:
            need(now >= s["stop"]+self.plan["cooldown_ms"] and
                 item["recovered"] == pin([self.root,case,s["state"],s["last"],n,"cleared"]), "not recovered")
        else:
            need(item["recovered"] is None, "unsolicited recovery")
        need(s["attempts"] < self.plan["max_attempts"], "attempts exhausted")
        reserve = self.plan["reserve"]
        left = self.meter()["available"]
        need(s["charge"] + reserve["elapsed_ms"] <= self.plan["per_case_ms"] and
             all(left[k] >= reserve[k] for k in AXES), "reserve cap")
        token = pin([SCHEMA,self.root,self.head,case,j["context"],n,s["attempts"]+1,now])
        self.open[token] = dict(case=case,start=now,begin=n,staged=None)
        s.update(state="reserved",attempts=s["attempts"]+1,ticket=token)
        return token

    def terminal(self, item, now):
        fields(item, "op at ticket fence terminal controls status cpu_ms solver_ms results")
        ticket = item["ticket"]
        need(valid(ticket) and ticket in self.open, "no active attempt")
        job = self.open[ticket]
        need(job["staged"] is None, "already delivered")
        i = job["case"]
        j, s = self.jobs[i], self.slots[i]
        for key in ("fence","terminal"):
            h = item[key]
            need(valid(h) and h not in self.proofs, "worker evidence reused")
            self.proofs.add(h)
        status = item["status"]
        need(type(status) is str and status in FINAL|RETRY, "untrusted terminal")
        results = item["results"]
        check = status == "checked" or (status in RETRY and item["controls"] is not None)
        need(item["controls"] == (j["controls"] if check else None), "control failure")
        need(type(results) is list and (check or not results), "unverified prefix")
        elapsed = max(1,natural(now-job["start"]))
        cost = dict(elapsed_ms=elapsed,cpu_ms=natural(item["cpu_ms"]),solver_ms=natural(item["solver_ms"]))
        need(cost["solver_ms"] <= elapsed and (not results or cost["solver_ms"] > 0), "duration")
        end = job["begin"]+len(results)
        need(end <= len(j["units"]) and (end == len(j["units"])) == (status=="checked"), "bad extent")
        for k,r in enumerate(results,job["begin"]):
            fields(r, "ordinal unit before after output verification")
            need(natural(r["ordinal"])==k and r["unit"]==j["units"][k] and
                 r["before"]==j["boundaries"][k] and r["after"]==j["boundaries"][k+1]
                 and valid(r["output"]), "stream changed")
            key = [self.root,ticket,self.plan["checker"],j["controls"],k,r["unit"],r["before"],r["after"],r["output"]]
            need(r["verification"] == pin(key), "verification mismatch")
        job["staged"] = dict(receipt=pin(item),results=results,status=status,stop=now,cost=cost)
        s["state"] = "staged"
        if status in ("model_throttle","ssd_throttle"):
            self.pause[ticket] = dict(status=status,until=now+self.plan["cooldown_ms"],receipt=pin(item))
        # An unacknowledged delivery still occupies its entire reservation.
        if any(cost[k] > self.plan["reserve"][k] for k in AXES):
            self.overrun = True
        return pin(item)

    def ack(self, item):
        fields(item, "op at ticket receipt")
        ticket = item["ticket"]
        need(valid(ticket) and ticket in self.open, "unreserved")
        job = self.open[ticket]
        record = job["staged"]
        need(record is not None and record["receipt"] == item["receipt"], "wrong delivery")
        s = self.slots[job["case"]]
        cost = record["cost"]
        for a in AXES:
            self.used[a] += cost[a]
        s["charge"] += cost["elapsed_ms"]
        # Late or over-budget output stays in the event log, outside the accepted prefix.
        bad = any(cost[a] > self.plan["reserve"][a] for a in AXES)
        state = "withdrawn" if s["withdrawn"] else "overrun" if bad else record["status"]
        if state in RETRY|{"checked"}:
            s["accepted"].extend(record["results"])
        if state in RETRY and s["attempts"] >= self.plan["max_attempts"]:
            state = "deferred"
        s.update(state=state, ticket=None, stop=record["stop"], last=record["receipt"])
        self.returns[ticket] = record["receipt"]
        del self.open[ticket]
        return state

    def apply(self, item):
        need(type(item) is dict and "at" in item and "op" in item, "malformed event")
        now = natural(item["at"])
        need(now >= self.time, "clock reversal")
        op = item["op"]
        if op == "claim":
            result = self.claim(item,now)
        elif op == "terminal":
            result = self.terminal(item,now)
        elif op == "ack":
            result = self.ack(item)
        elif op == "unknown":
            fields(item, "op at ticket")
            ticket = item["ticket"]
            need(valid(ticket) and ticket in self.open, "unknown job")
            s = self.slots[self.open[ticket]["case"]]
            need(s["state"]=="reserved","cannot lose terminal")
            s["state"] = result = "delivery_unknown"
        elif op == "restore":
            fields(item,"op at ticket receipt health")
            ticket = item["ticket"]
            need(valid(ticket) and ticket in self.pause and ticket in self.returns,"no settled throttle")
            reason = self.pause[ticket]
            need(now >= reason["until"] and item["receipt"] == reason["receipt"]
                 and valid(item["health"]) and item["health"] not in self.proofs, "health check")
            self.proofs.add(item["health"])
            del self.pause[ticket]
            result = "restored"
        elif op == "withdraw":
            fields(item, "op at case")
            i = item["case"]
            need(valid(i) and i in self.slots and not self.slots[i]["withdrawn"], "invalid withdrawal")
            s = self.slots[i]
            s["withdrawn"] = True
            if not s["ticket"]:
                s["state"] = "withdrawn"
            result = "withdrawn"
        else:
            raise ValueError("unknown operation")
        self.sequence += 1
        self.head = pin([self.head,self.sequence,item])
        self.time = now
        return result


class Book:
    """Independent expected head is mandatory for reads and writes. Never auto-trust a restored DB."""
    def __init__(self, path, plan, registration, create=False):
        self.path = Path(path).absolute()
        self.plan = load(wire(plan))
        shape(self.plan)
        self.root = pin(self.plan)
        need(self.root == registration and self.path.resolve()==self.path, "plan or path")
        if create:
            with self.path.open("xb"):
                pass
            with self.connection() as db:
                db.execute("CREATE TABLE events(n INTEGER PRIMARY KEY, payload BLOB NOT NULL, head TEXT NOT NULL)")
                db.execute("CREATE TABLE metadata(root TEXT NOT NULL)")
                db.execute("INSERT INTO metadata VALUES (?)",(self.root,))

    @contextmanager
    def connection(self):
        need(self.path.resolve()==self.path and self.path.is_file() and self.path.stat().st_nlink==1,"store")
        with closing(sqlite3.connect(self.path.as_uri()+"?mode=rw",uri=True,timeout=2,
                                     isolation_level=None)) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            need(db.execute("PRAGMA journal_mode=DELETE").fetchone()[0]=="delete","journal")
            db.execute("PRAGMA synchronous=EXTRA")
            db.execute("BEGIN IMMEDIATE")
            try:
                yield db
                db.commit()
            except BaseException:
                db.rollback()
                raise

    def _read(self, db, expected):
        need(pin(self.plan)==self.root and db.execute("SELECT root FROM metadata").fetchall()==[(self.root,)],
             "registration drift")
        state = State(self.plan)
        for n, payload, head in db.execute("SELECT n,payload,head FROM events ORDER BY n"):
            state.apply(load(payload))
            need(state.head==head and state.sequence==n,"damaged ledger")
        if type(expected) is tuple:
            need(state.head in expected, "head drift")
        else:
            need(expected == state.head, "head drift")
        return state

    def read(self, expected):
        need(valid(expected), "missing expected head")
        with self.connection() as db:
            return self._read(db,expected)

    def intent(self, expected, item):
        """Host persists this exact intent separately before making the change."""
        state = self.read(expected)
        data = load(wire(item))
        state.apply(data)
        return dict(root=self.root, previous=expected, successor=state.head, count=state.sequence, item=data)

    def resolve(self, pending, expected_intent):
        """After interruption accept the old or exact intended new head. Never enqueue here."""
        fields(pending, "root previous successor count item")
        need(pin(pending)==expected_intent and pending["root"]==self.root and valid(pending["previous"])
             and pending["successor"] == pin([pending["previous"],natural(pending["count"],1),pending["item"]]),
             "unexpected transition")
        with self.connection() as db:
            state = self._read(db,(pending["previous"],pending["successor"]))
            if state.head==pending["previous"]:
                need(state.sequence+1==pending["count"],"wrong ordinal")
                return "uncommitted",state.head
            need(state.sequence==pending["count"],"wrong successor")
            return "committed",state.head

    def change(self, expected, item):
        need(valid(expected), "missing expected head")
        item = load(wire(item))
        need(type(item) is dict, "event type")
        with self.connection() as db:
            state = self._read(db,expected)
            op, token = item.get("op"), item.get("ticket")
            if op in ("terminal","ack") and valid(token):
                receipt = state.returns.get(token)
                if receipt is None and token in state.open and op=="terminal":
                    staged = state.open[token]["staged"]
                    receipt = staged and staged["receipt"]
                if receipt is not None:
                    if op=="ack":
                        fields(item,"op at ticket receipt")
                        natural(item["at"])
                    need(receipt == (pin(item) if op=="terminal" else item["receipt"]), "conflicting duplicate")
                    return state.head,"duplicate"
            result = state.apply(item)
            db.execute("INSERT INTO events VALUES (?,?,?)",(state.sequence,wire(item),state.head))
            return state.head,result

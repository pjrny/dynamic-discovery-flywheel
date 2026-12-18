"""A serialized local coordinator journal. Give no worker access to this database."""
from collections import Counter
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
import re
import secrets
import sqlite3
import time

VERSION = "offline-receipts/1"
ROOT = Path(__file__).resolve().parents[1]
ZERO = "0" * 64
RETRY = frozenset(("timeout", "model_throttle", "ssd_throttle"))
STATUSES = RETRY | {"checked", "held", "control_failed", "error", "disagreement"}
LIMIT = 2**53 - 1


class LedgerError(ValueError):
    """Rejected operation. Do not dispatch a worker on rejection."""


def _require(condition, message):
    if not condition:
        raise LedgerError(message)


def _integer(n, low=0):
    _require(type(n) is int and low <= n <= LIMIT, "invalid integer")


def _digest(s):
    _require(type(s) is str and re.fullmatch("[0-9a-f]{64}", s) and s != ZERO, "expected a SHA-256 pin")


def _canonical(value):
    def check(v):
        if type(v) is dict:
            for key, item in v.items():
                _require(type(key) is str, "JSON map requires string keys")
                check(item)
        elif type(v) is list:
            for item in v:
                check(item)
        else:
            _require(v is None or type(v) in (bool, int, str) or
                     type(v) is float and math.isfinite(v), "invalid JSON value")
    check(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def pin(value):
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _now():
    return time.time_ns() // 1_000_000


def _settings(wall, cpu, attempts, cooldown, case_wall, case_cpu):
    for n in (wall, cpu, attempts, case_wall, case_cpu):
        _integer(n, 1)
    _integer(cooldown)
    _require(case_wall <= wall and case_cpu <= cpu, "case limit exceeds shared allowance")
    return dict(wall_cap_ms=wall, cpu_cap_ms=cpu, max_attempts=attempts, cooldown_ms=cooldown,
                case_wall_cap_ms=case_wall, case_cpu_cap_ms=case_cpu)


def _request(case, stage, context, mode, request, wall_ms, cpu_ms, arm, depends_on, spend_usd):
    for k in (case, context, request, arm):
        _digest(k)
    _require(type(stage) is str and re.fullmatch("[a-z][a-z0-9_-]{0,31}", stage), "invalid stage")
    _require(type(mode) is str and mode in ("cooperative","sealed"), "invalid sharing mode")
    if depends_on is not None:
        _digest(depends_on)
        _require(mode == "cooperative", "sealed tasks cannot take feedback")
    _integer(wall_ms, 1)
    _integer(cpu_ms, 1)
    _integer(spend_usd)
    _require(spend_usd == 0, "external spend prohibited")
    return dict(case=case, stage=stage, context=context, mode=mode, request=request, arm=arm,
                depends_on=depends_on, wall_ms=wall_ms, cpu_ms=cpu_ms, spend_usd=0)


def _return(token, status, evidence, result, controls_passed, wall_ms, cpu_ms, spend_usd):
    _digest(token)
    _digest(evidence)
    _integer(wall_ms, 1)
    _integer(cpu_ms)
    _integer(spend_usd)
    _require(spend_usd == 0, "external spend prohibited")
    _require(type(status) is str and status in STATUSES, "unknown terminal status")
    if status == "checked":
        _require(controls_passed is True, "checked result requires passing controls")
        _digest(result)
    else:
        _require(result is None, "non-checked response cannot carry a result")
        expected = False if status == "control_failed" else None
        _require(controls_passed is expected, "invalid control state")
    return dict(token=token, status=status, evidence=evidence, result=result,
                controls_passed=controls_passed, wall_ms=wall_ms, cpu_ms=cpu_ms, spend_usd=0)


class _Index:
    """Derived in memory. Only immutable event rows persist."""

    def __init__(self, settings):
        self.settings = settings
        self.seq, self.head, self.last_ms = 0, ZERO, 0
        self.requests, self.claims, self.terminal, self.results = {}, {}, {}, {}
        self.context_modes = {}
        self.evidence, self.keys = set(), {}
        self.live, self.costs, self.counts = set(), Counter(), Counter()
        self.closed = None

    def _budget(self, case, request):
        for entity, prefix in ((None, ""), (case, "case_")):
            for axis in ("wall", "cpu"):
                committed = sum(self.costs[entity, kind, axis] for kind in ("charged", "reserved"))
                _require(committed + request[axis+"_ms"] <= self.settings[prefix+axis+"_cap_ms"],
                         "insufficient unreserved capacity")

    def _account(self, case, counters, kind, sign=1):
        for entity in (None, case):
            for axis in ("wall", "cpu"):
                self.costs[entity, kind, axis] += sign*counters[axis+"_ms"]

    def _claim(self, request, receipt, now):
        x = _request(**request)
        _require(not self.counts["overrun"], "reservation overrun hold")
        _require(x["request"] not in self.requests, "attempt already reserved")
        # A new arm, stage or request cannot change a context's visibility.
        # Replay reconstructs the binding even for withdrawn and interrupted attempts.
        _require(self.context_modes.get(x["context"], x["mode"]) == x["mode"], "context mode mismatch")
        key = tuple(x[k] for k in ("case", "stage", "context", "mode", "arm"))
        history = self.keys.get(key, [])
        _require(len(history) < self.settings["max_attempts"], "attempt cap")
        if history:
            previous = self.terminal.get(history[-1])
            _require(previous and previous["status"] in RETRY, "duplicate, in flight or final")
            _require(now - previous["at"] >= self.settings["cooldown_ms"], "cooldown")
            prior = self.claims[history[-1]]
            _require(all(prior[k] == x[k] for k in ("depends_on","wall_ms","cpu_ms")), "retry changed scope")
        if x["depends_on"]:
            source = self.results.get(x["depends_on"])
            _require(source and source["mode"] == "cooperative" and source["arm"] != x["arm"] and
                     all(source[k] == x[k] for k in ("case","stage","context")), "incompatible dependency")
        self._budget(x["case"], x)
        self.context_modes[x["context"]] = x["mode"]
        self.requests[x["request"]] = receipt
        self.claims[receipt] = x
        self.live.add(receipt)
        self.keys.setdefault(key, []).append(receipt)
        self._account(x["case"], x, "reserved")
        self.counts["cooperative_dependencies"] += int(x["depends_on"] is not None)

    def _end(self, kind, body, receipt, now):
        token = body["token"]
        _digest(token)
        _require(token in self.live, "no live claim")
        claim = self.claims[token]
        if kind == "finish":
            row = _return(**body)
            _require(row["evidence"] not in self.evidence, "evidence already used")
            self.evidence.add(row["evidence"])
            status = row["status"]
            if any(row[axis] > claim[axis] for axis in ("wall_ms","cpu_ms")):
                status = "overrun"
            if status == "checked":
                self.results[receipt] = claim
            self._account(claim["case"], row, "observed")
        else:
            _require(kind in ("withdrawn", "interrupted") and set(body)=={"token"}, "invalid cancellation")
            row, status = claim, kind
        self.live.remove(token)
        self._account(claim["case"], claim, "reserved", -1)
        self._account(claim["case"], row, "charged")
        self.counts[status] += 1
        self.terminal[token] = dict(kind=kind, body=body, receipt=receipt, status=status, at=now)

    def apply(self, seq, parent, kind, at, body, receipt):
        _integer(at, 1)
        _require(seq == self.seq+1 and parent == self.head and at >= self.last_ms and
                 not self.closed and type(body) is dict, "chronology, chain or closure mismatch")
        _require(pin([VERSION,seq,parent,kind,at,body]) == receipt, "receipt digest differs")
        if seq == 1:
            _require(kind == "open" and set(body)=={"window","settings"} and
                     pin(body["settings"]) == pin(self.settings), "window parameter mismatch")
            _digest(body["window"])
        elif kind == "reserve":
            self._claim(body,receipt,at)
        elif kind == "close":
            _require(not body and not self.live, "unsettled claims")
            self.closed = receipt
        else:
            self._end(kind,body,receipt,at)
        self.seq, self.head, self.last_ms = seq, receipt, at


class Ledger:
    """Each database binds one finite window. A trusted coordinator owns the file."""

    def __init__(self, path, *, wall_cap_ms, cpu_cap_ms, max_attempts=3, cooldown_ms=5000,
                 case_wall_cap_ms=None, case_cpu_cap_ms=None):
        self._settings = _settings(wall_cap_ms, cpu_cap_ms, max_attempts, cooldown_ms,
            wall_cap_ms if case_wall_cap_ms is None else case_wall_cap_ms,
            cpu_cap_ms if case_cpu_cap_ms is None else case_cpu_cap_ms)
        p = Path(path)
        _require(p.is_absolute() and not str(p).startswith(("\\\\", "//")), "use an absolute local path")
        p = p.resolve()
        _require(not p.is_relative_to(ROOT) and p.parent.is_dir() and
                 p.suffix.lower() in (".sqlite", ".sqlite3", ".db"), "choose a private database outside the kit")
        _require(not p.exists() or p.is_file() and p.stat().st_nlink == 1, "invalid database path")
        self._db = sqlite3.connect(p, isolation_level=None, timeout=10)
        self._state = _Index(self._settings)
        try:
            self._db.execute("PRAGMA trusted_schema=OFF")
            self._db.execute("PRAGMA synchronous=FULL")
            self._db.execute("BEGIN IMMEDIATE")
            entries = self._db.execute("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall()
            if not entries:
                self._db.execute("""CREATE TABLE receipts(seq INTEGER PRIMARY KEY, parent TEXT NOT NULL,
                    kind TEXT NOT NULL, at INTEGER NOT NULL, body TEXT NOT NULL, digest TEXT NOT NULL UNIQUE)""")
                for op in ("UPDATE","DELETE"):
                    self._db.execute(f"""CREATE TRIGGER guard_{op} BEFORE {op} ON receipts
                                     BEGIN SELECT RAISE(ABORT,'append only'); END""")
                self._append("open", dict(window=secrets.token_hex(32), settings=self._settings))
            else:
                _require({k for k, in entries}=={"receipts","guard_UPDATE","guard_DELETE"}, "unexpected schema")
                self._reload()
                _require(self._state.seq>0, "missing window header")
            self._db.commit()
        except BaseException:
            self._db.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self,*args):
        self._db.close()

    def _reload(self):
        s=self._state
        if s.seq:
            _require(self._db.execute("SELECT digest FROM receipts WHERE seq=?",(s.seq,)).fetchone()
                     ==(s.head,), "journal rollback")
        for seq,prev,kind,at,raw,digest in self._db.execute(
                "SELECT * FROM receipts WHERE seq>? ORDER BY seq",(s.seq,)):
            body=json.loads(raw)
            _require(_canonical(body)==raw,"noncanonical event")
            s.apply(seq,prev,kind,at,body,digest)

    @contextmanager
    def _transaction(self):
        self._db.execute("BEGIN IMMEDIATE")
        try:
            self._reload()
            yield self._state
            self._db.commit()
        except BaseException:
            self._db.rollback()
            self._state=_Index(self._settings)
            raise

    def _append(self,kind,body):
        s=self._state
        seq,parent,at=s.seq+1,s.head,_now()
        receipt=pin([VERSION,seq,parent,kind,at,body])
        s.apply(seq,parent,kind,at,body,receipt)
        self._db.execute("INSERT INTO receipts VALUES(?,?,?,?,?,?)",
                         (seq,parent,kind,at,_canonical(body),receipt))
        return receipt

    def reserve(self, *, case, stage, context, mode, request, wall_ms, cpu_ms, arm=None,
                depends_on=None, spend_usd=0):
        """Only a fresh successful reservation authorizes one launch."""
        payload=_request(case,stage,context,mode,request,wall_ms,cpu_ms,
                         pin(["default",mode]) if arm is None else arm,depends_on,spend_usd)
        with self._transaction():
            return self._append("reserve", payload)

    def _settle(self,kind,payload):
        _digest(payload["token"])
        with self._transaction() as s:
            prior=s.terminal.get(payload["token"])
            if prior:
                _require(prior["kind"]==kind and prior["body"]==payload,"conflicting or withdrawn return")
                return prior["receipt"]
            return self._append(kind,payload)

    def finish(self,token,*,status,evidence,wall_ms,cpu_ms,result=None,controls_passed=None,spend_usd=0):
        data=_return(token,status,evidence,result,controls_passed,wall_ms,cpu_ms,spend_usd)
        return self._settle("finish",data)

    def withdraw(self,token):
        return self._settle("withdrawn",dict(token=token))

    def interrupt(self,token):
        return self._settle("interrupted",dict(token=token))

    def lookup(self,request):
        _digest(request)
        with self._transaction() as s:
            token=s.requests.get(request)
            if token is None:
                return None
            record=s.terminal.get(token,{})
            return dict(token=token, status=record.get("status","reserved"), receipt=record.get("receipt"))

    def summary(self,case=None):
        if case is not None:
            _digest(case)
        with self._transaction() as s:
            d=dict(window_closed=s.closed is not None,events=s.seq,head=s.head,external_usd=0,admissions=0,
                   q=None,window_status_counts=dict(s.counts),window_in_flight=len(s.live))
            for axis in ("wall","cpu"):
                cap=self._settings[("case_" if case else "")+axis+"_cap_ms"]
                for kind in ("charged","observed","reserved"):
                    d[kind+"_"+axis+"_ms"]=s.costs[case,kind,axis]
                d["remaining_"+axis+"_ms"]=max(0,cap-d["charged_"+axis+"_ms"]-d["reserved_"+axis+"_ms"])
            d["observed_solver_hours"]=d["observed_wall_ms"]/3600000
            return d

    def close_window(self):
        with self._transaction() as s:
            return s.closed or self._append("close",{})

    def result_pin(self,receipt,*,closure):
        """Only controlled post-close comparison may retrieve a checked result digest."""
        _digest(receipt)
        _digest(closure)
        with self._transaction() as s:
            _require(s.closed==closure and receipt in s.results,"sealed or unverified")
            claim=s.results[receipt]
            return s.terminal[s.requests[claim["request"]]]["body"]["result"]

    def verify(self,expected_head=None):
        """Replay all events and optionally compare an externally pinned head."""
        if expected_head is not None:
            _digest(expected_head)
        self._state=_Index(self._settings)
        with self._transaction() as s:
            _require(s.seq>0 and (expected_head is None or s.head==expected_head),"unexpected receipt head")
            return s.head

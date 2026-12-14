"""Private post-run referrals. Trusted coordinator and replaceable local reviewers."""
from hashlib import sha256
from pathlib import Path
import hmac
import json
import os
import re
import secrets
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
WORKER = ROOT / "worker.py"
ZERO = "0" * 64
LIMIT = 4_194_304
ROLES = ("cover", "reuse", "triage", "check")
OPTIONS = {
    "scope": ("paper_forensics", "verifier"),
    "analysis": ("analytics", "verifier"),
    "verify": ("verifier", "methods"),
    "method": ("methods", "verifier"),
    "policy": ("governance",),
    "assumptions": ("governance", "paper_forensics"),
    "units": ("taxonomy", "analytics"),
    "unknown": (),
}
TEAMS = {team for choices in OPTIONS.values() for team in choices}
PROMPTS = {
    "cover": "Is every left handle the source of one edge? complete or incomplete",
    "reuse": "Do two distinct left handles share a right handle? shared or unlinked",
    "triage": "Choose a qualified reviewer for this obligation, or abstain.",
    "check": "Give a separate referral for this obligation, or abstain.",
}


class Hold(ValueError):
    pass


def need(ok, code):
    if not ok:
        raise Hold(code)


def exact(value, names):
    need(type(value) is dict and set(value) == set(names.split()), "fields")


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def digest(data):
    return sha256(data).hexdigest()


def pin(obj):
    return digest(encode(obj))


def unique(pairs):
    need(len(dict(pairs)) == len(pairs), "duplicate key")
    return dict(pairs)


def decode(raw, limit=LIMIT):
    need(type(raw) is bytes and 0 < len(raw) <= limit, "message size")
    try:
        return json.loads(raw.decode("ascii"), object_pairs_hook=unique,
                          parse_constant=lambda x: need(False, "number"))
    except (ValueError, RecursionError):
        raise Hold("encoding") from None


def valid(value, size=64):
    return type(value) is str and re.fullmatch("[0-9a-f]{%d}" % size, value) and value != "0" * size


def revision():
    return dict(schema="referrals/1", coordinator=digest((ROOT / "review.py").read_bytes()),
                worker=digest(WORKER.read_bytes()), taxonomy=pin(OPTIONS),
                prompts={k: pin(v) for k, v in PROMPTS.items()},
                runtime=[sys.implementation.name, *sys.version_info[:3]])


def actors():
    return dict.fromkeys(ROLES, digest(WORKER.read_bytes()))


def validate(plan):
    exact(plan, "snapshot reviewers items")
    need(valid(plan["snapshot"]), "source snapshot")
    exact(plan["reviewers"], " ".join(ROLES))
    need(all(valid(v) for v in plan["reviewers"].values()), "reviewer revision")
    items = plan["items"]
    need(type(items) is list and 1 <= len(items) <= 600, "queue limit")
    tickets, seen = {}, set()
    for item in items:
        exact(item, "ticket prior notes")
        k, prior, notes = item["ticket"], item["prior"], item["notes"]
        need(valid(k) and k not in tickets, "ticket")
        need(prior is None or type(prior) is str and prior in TEAMS, "prior")
        need(type(notes) is list and 1 <= len(notes) <= 12, "notes")
        for note in notes:
            exact(note, "source anchor group topic")
            source = note["source"]
            need(valid(source) and source not in seen, "duplicate source")
            seen.add(source)
            need(all(note[p] is None or valid(note[p]) for p in ("anchor", "group")), "link")
            need(type(note["topic"]) is str and note["topic"] in OPTIONS, "topic")
        tickets[k] = item
    need(len(encode(plan)) <= LIMIT, "plan size")
    return tickets


def local(frame):
    """Run the fixed code in an empty directory with no inherited user config."""
    env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR") if k in os.environ}
    with tempfile.TemporaryDirectory() as tmp:
        env.update(TMP=tmp, TEMP=tmp, TMPDIR=tmp)
        result = subprocess.run([sys.executable, "-I", "-B", "-S", str(WORKER)],
                                input=frame, cwd=tmp, capture_output=True, timeout=5, env=env)
    need(result.returncode == 0 and not result.stderr, "reviewer")
    return result.stdout


class Session:
    """Use a trusted private folder. Only the card and reply cross a role boundary."""

    def __init__(self, path, plan=None, expected=None):
        path = Path(path)
        need(path.name.endswith(".db") and not path.is_symlink(), "store")
        current = revision()
        if plan is not None:
            validate(plan)
            with path.open("xb"):
                pass
        else:
            need(path.is_file(), "missing journal")
        self.db = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True,
                                  isolation_level=None, timeout=3)
        self.db.execute("PRAGMA trusted_schema=OFF")
        self.db.execute("PRAGMA synchronous=FULL")
        try:
            if plan is not None:
                self.db.execute("BEGIN IMMEDIATE")
                self.db.execute("CREATE TABLE events(n INTEGER PRIMARY KEY, body BLOB, head TEXT)")
                first = encode(dict(binding=current, plan=plan))
                self.db.execute("INSERT INTO events VALUES(1,?,?)", (first, digest(first)))
                self.db.execute("COMMIT")
            self.n, self.head = 0, ZERO
            self.pending, self.used, self.log, self.stopped = {}, {}, {}, set()
            for n, raw, head in self.db.execute("SELECT n,body,head FROM events ORDER BY n"):
                need(n == self.n + 1 and type(raw) is bytes, "sequence")
                need(head == digest((self.head.encode() if self.n else b"") + raw), "chain")
                event = decode(raw, LIMIT + 8192)
                need(encode(event) == raw, "canonical bytes")
                if self.n == 0:
                    exact(event, "binding plan")
                    need(event["binding"] == current, "changed rules")
                    self.plan = event["plan"]
                    self.items = validate(self.plan)
                    self.log = {k: [] for k in self.items}
                    self.root = head
                    self.counts = {}
                    for item in self.items.values():
                        for note in item["notes"]:
                            for link in ("group", "anchor"):
                                value = note[link]
                                if value:
                                    k = (link, value)
                                    self.counts[k] = self.counts.get(k, 0) + 1
                else:
                    self._apply(event)
                self.n, self.head = n, head
            need(self.n and (expected is None or expected == self.head), "journal head")
        except Exception:
            self.close()
            raise

    def close(self):
        self.db.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def _shared(self, key):
        return any(self.counts.get((link, note[link]), 0) > 1
                   for note in self.items[key]["notes"] for link in ("group", "anchor"))

    def _tasks(self, key):
        return list(dict.fromkeys(n["topic"] for n in self.items[key]["notes"]))

    def _state(self, key):
        if key in self.stopped:
            return "withdrawn", None
        results = self.log[key]
        if any(x["answer"] in ("hold", "abstain", "timeout", "invalid", "failed") for x in results):
            return "held", None
        if not results:
            return "cover", None
        if results[0]["answer"] != "complete" or any(n["anchor"] is None for n in self.items[key]["notes"]):
            return "missing_link", None
        if len(results) == 1:
            return "reuse", None
        shared = self._shared(key)
        if results[1]["answer"] != ("shared" if shared else "unlinked"):
            return "disagreement", None
        index = 2
        for task in self._tasks(key):
            if len(results) == index:
                return "triage", task
            proposal = results[index]["answer"]
            index += 1
            if proposal not in OPTIONS[task]:
                return "disagreement", None
            if shared or proposal != OPTIONS[task][0] or self.items[key]["prior"] not in (None, proposal):
                if len(results) == index:
                    return "check", task
                if results[index]["answer"] != proposal:
                    return "disagreement", None
                index += 1
        return "proposed", None

    def _frame(self, key, request):
        role, task = self._state(key)
        need(role in ROLES, "closed")

        def fresh(number):
            # Handles have a fresh, independent namespace on each issued request.
            return hmac.new(bytes.fromhex(request), str(number).encode(), "sha256").hexdigest()[:32]

        if role == "cover":
            notes = self.items[key]["notes"]
            left = [fresh(i) for i in range(len(notes))]
            data = dict(left=left, arcs=[[left[i], fresh(i + 32)] for i, n in enumerate(notes) if n["anchor"]])
        elif role == "reuse":
            # Only an equality witness. No peer count, source, family or persistent ID.
            data = dict(left=[fresh(0), fresh(1)],
                        arcs=[[fresh(0), fresh(2)], [fresh(1), fresh(2 if self._shared(key) else 3)]])
        else:
            data = dict(topic=task)
        return dict(request=request, role=role, data=data)

    def _check(self, event):
        exact(event, "ticket op request answer")
        k, req, op, value = (event[p] for p in ("ticket", "request", "op", "answer"))
        need(valid(k) and k in self.items and k not in self.stopped, "unknown or withdrawn")
        if op == "withdraw":
            need(req is None and value is None, "withdrawal")
            return
        need(valid(req, 32), "request")
        if op == "issue":
            need(value is None and k not in self.pending and req not in self.used, "in flight")
            self._frame(k, req)
            return
        need(self.pending.get(k) == req, "expired")
        role, _ = self._state(k)
        if op == "error":
            need(value in ("timeout", "invalid", "failed"), "failure")
            return
        options = {"cover": ("complete", "incomplete"), "reuse": ("shared", "unlinked")}
        need(op in ("manual", "reply") and type(value) is str and
             (value in options.get(role, TEAMS) or value in ("abstain", "hold")), "answer")

    def _apply(self, event):
        self._check(event)
        key, request = event["ticket"], event["request"]
        if event["op"] == "withdraw":
            self.stopped.add(key)
            self.pending.pop(key, None)
        elif event["op"] == "issue":
            self.pending[key] = request
            self.used[request] = key
        else:
            role, task = self._state(key)
            frame = self._frame(key, request)
            self.log[key].append(dict(role=role, topic=task, request=request,
                                      reviewer=None if event["op"] == "manual" else self.plan["reviewers"][role],
                                      card=pin(frame), answer=event["answer"], op=event["op"]))
            del self.pending[key]

    def _append(self, key, operation, request=None, answer=None):
        event = dict(op=operation, ticket=key, request=request, answer=answer)
        self._check(event)
        raw = encode(event)
        new_head = digest(self.head.encode() + raw)
        self.db.execute("BEGIN IMMEDIATE")
        try:
            current = self.db.execute("SELECT n,head FROM events ORDER BY n DESC LIMIT 1").fetchone()
            need(current == (self.n, self.head), "concurrent update")
            self.db.execute("INSERT INTO events VALUES(?,?,?)", (self.n + 1, raw, new_head))
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        self._apply(event)
        self.n += 1
        self.head = new_head

    def issue(self, key):
        request = secrets.token_hex(16)
        self._append(key, "issue", request)
        return encode(self._frame(key, request))

    def receive(self, raw):
        return self._receive(raw, "manual")

    def _receive(self, raw, origin):
        reply = decode(raw, 512)
        exact(reply, "request answer")
        request, value = reply["request"], reply["answer"]
        need(valid(request, 32) and request in self.used and type(value) is str, "unbound")
        key = self.used[request]
        need(key not in self.stopped, "withdrawn")
        for record in self.log[key]:
            if record["request"] == request:
                need(record["op"] == origin and record["answer"] == value, "conflict")
                return "duplicate"
        self._append(key, origin, request, value)
        return "recorded"

    def withdraw(self, key):
        if key not in self.stopped:
            self._append(key, "withdraw")

    def work(self, adapter=local, overrides=None, *, pins=None):
        """Adapters are trusted local functions. Never replay a lost delivery."""
        overrides = {} if overrides is None else overrides
        need(type(overrides) is dict and set(overrides) <= set(ROLES), "roles")
        assigned = actors() if pins is None else pins
        need(assigned == self.plan["reviewers"], "reviewer mismatch")
        table = {r: overrides.get(r, adapter) for r in ROLES}
        for role, fn in table.items():
            need(callable(fn) and (fn is local) == (assigned[role] == actors()[role]), "reviewer identity")
        for key in self.items:
            while key not in self.pending and self._state(key)[0] in ROLES:
                role = self._state(key)[0]
                if table[role] is local:
                    need(digest(WORKER.read_bytes()) == assigned[role], "worker changed")
                card = self.issue(key)
                request = self.pending[key]
                try:
                    raw = table[role](card)
                    reply = decode(raw, 512)
                    exact(reply, "request answer")
                    need(reply["request"] == request, "wrong request")
                    self._receive(raw, "reply")
                    continue
                except (subprocess.TimeoutExpired, TimeoutError):
                    why = "timeout"
                except Hold:
                    why = "invalid"
                except Exception:
                    why = "failed"
                self._append(key, "error", request, why)
        return self.summary()

    def report(self, key):
        status, _ = self._state(key)
        if key in self.pending:
            status = "in_flight"
        log = self.log[key]
        proposed = []
        if status == "proposed":
            proposed = list(dict.fromkeys(r["answer"] for r in log if r["role"] == "triage"))
        return dict(ticket=key, status=status, existing=self.items[key]["prior"], proposed=proposed,
                    linked=self._shared(key), records=[r.copy() for r in log], independent=False,
                    dispatch=False, admitted=False, scientific_q=None)

    def summary(self):
        counts = {}
        for key in self.items:
            status = self.report(key)["status"]
            counts[status] = counts.get(status, 0) + 1
        return dict(binding=self.root, head=self.head, events=self.n, items=len(self.items),
                    counts=counts,
                    responses=sum(e["op"] in ("reply", "manual") for row in self.log.values() for e in row),
                    errors=sum(e["op"] == "error" for row in self.log.values() for e in row),
                    admissions=0, scientific_q=None, dispatch=False, independent=False)


def main(args):
    need(len(args) == 2, "usage")
    command, path = args
    plan = decode(sys.stdin.buffer.read(LIMIT + 1)) if command == "create" else None
    with Session(path, plan) as session:
        if command == "work":
            return session.work()
        if command == "export":
            return dict(summary=session.summary(), referrals=[session.report(k) for k in session.items])
        if command == "withdraw":
            doc = decode(sys.stdin.buffer.read(513), 512)
            exact(doc, "ticket")
            session.withdraw(doc["ticket"])
        else:
            need(command in ("create", "status"), "command")
        return session.summary()


if __name__ == "__main__":
    try:
        print(encode(main(sys.argv[1:])).decode())
    except Exception:
        print('{"status":"held"}')
        sys.exit(2)

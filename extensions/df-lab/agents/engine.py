"""Trusted, single-writer controller for the synthetic demonstration."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import subprocess
import sys

from .worker import ADAPTERS, LIMIT, REGISTRY, ROLES, Hold, encode, need, parse, pin, role_spec, validate

WORKER = Path(__file__).with_name("worker.py").resolve()
GRAPH = {"nodes": ["N1", "N2", "N3"], "edges": [["N1", "R1", "N2"], ["N3", "R2", "N2"]]}
AXES = [["A1", "V1"], ["A2", "V3"]]


def binding():
    return {"architecture": "toy/2", "governance": "review-only/1",
            "registry": {"namespace": "toy/axes", "version": "1", "digest": pin(REGISTRY)},
            "assumptions": pin(["inclusive", "positive-integer"]),
            "method": "sum-loop/1", "evaluator": "triangular-identity/1",
            "controls": pin([[1, 1], [4, 10]]), "adapter_revision": "2", "flow": pin(PARENTS), "max_starts": 20,
            "roles": {r: pin(role_spec(r)) for r in ROLES},
            "worker": hashlib.sha256(WORKER.read_bytes()).hexdigest(),
            "controller": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "interpreter": list(sys.version_info[:3])}


def isolated(frame, expected_worker):
    need(hashlib.sha256(WORKER.read_bytes()).hexdigest() == expected_worker, "worker changed")
    wire = encode(frame)
    need(len(wire) <= LIMIT)
    try:
        job = subprocess.run([sys.executable, "-I", "-S", "-B", str(WORKER)], input=wire,
                             cwd=WORKER.parent, env={}, shell=False, timeout=5,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, close_fds=True)
    except (OSError, subprocess.TimeoutExpired):
        raise Hold("worker unavailable") from None
    need(job.returncode == 0, "worker rejected frame")
    return parse(job.stdout)


def brief(cooperative=False):
    spec = role_spec("blind_match")
    card = {"brief": spec["brief"], "rules": spec["rules"], "input": {"graph": GRAPH},
            "answer_fields": {"challenge": "copy challenge", "transfer": "boolean"}}
    return {**card, "challenge": pin([binding(), cooperative, card])}


def operator_choice(response, cooperative=False):
    need(type(response) is dict and set(response) == {"challenge", "transfer"}, "operator fields")
    need(response["challenge"] == brief(cooperative)["challenge"], "stale challenge")
    need(type(response["transfer"]) is bool, "boolean required")
    return response["transfer"]


@dataclass(frozen=True, eq=False)
class Grant:
    slot: str
    role: str
    actor: str
    context: str
    data: bytes
    parents: tuple[str, ...]



PARENTS = {
    "discovery": ("paper_forensics",),
    "blind_audit": ("projector",),
    "blind_match": ("projector",),
    "blind_broker": ("blind_audit", "blind_match"),
    "methods": ("discovery", "taxonomy", "blind_broker"),
    "predictor": ("methods",),
    "solver": ("coordinator", "methods", "predictor"),
    "verifier": ("solver",),
    "feedback": ("verifier",),
    "analytics": ("verifier",),
    "governance": ("methods", "verifier"),
}


class Session:
    """One synthetic case per session. Only controller-issued grants may advance it."""

    def __init__(self, adapter="structural", cooperative=False, *, n=10, response=None):
        need(adapter in ADAPTERS and type(cooperative) is bool, "unknown mode")
        need(adapter == "local-operator" or response is None, "unexpected reply")
        validate(ROLES["solver"][1], {"n": n})
        if adapter == "local-operator":
            need(n == 10, "operator fixture")
            choice = operator_choice(response, cooperative)
        else:
            choice = adapter == "structural"
        self.pins = binding()
        self.mode = {"adapter": adapter, "cooperative": cooperative, "n": n, "transfer": choice}
        self.context = pin([self.pins, self.mode])
        self.grants = {}
        self.cache = {}
        self.cancelled = set()
        self.attempted = set()
        self.receipts = []
        self._journal_pin = pin([])

    def lineage(self, role, data):
        """Bind inputs to committed upstream returns without forwarding private receipts."""
        required = PARENTS.get(role, ())
        need(all(r in self.cache for r in required), "unsettled prerequisite")
        parent = {r: parse(self.cache[r]) for r in required}
        expected = data
        match role:
            case "discovery":
                expected = {**parent["paper_forensics"], "witness": data["witness"]}
            case "blind_audit" | "blind_match":
                expected = parent["projector"]
            case "blind_broker":
                allowed = self.mode["transfer"] and parent["blind_match"]["transfer"]
                expected = {**parent["blind_audit"], "transfer": allowed}
            case "methods":
                expected = {**parent["discovery"], **parent["taxonomy"], **parent["blind_broker"]}
            case "predictor":
                expected = parent["methods"]
            case "solver":
                need(parent["coordinator"]["grant"] and parent["methods"]["ready"] and
                     parent["predictor"]["expects_artifact"], "ineligible plan")
                expected = {"n": self.mode["n"]}
            case "verifier":
                expected = {**parse(self.grants["solver"].data), **parent["solver"]}
            case "feedback":
                expected = {**parent["verifier"], "cooperate": self.mode["cooperative"], "width": 2}
            case "analytics":
                expected = {"flags": [parent["verifier"]["checked"]]}
            case "governance":
                expected = {**parent["methods"], **parent["verifier"]}
        need(encode(expected) == encode(data), "input differs from settled scope")
        return tuple(pin(r) for r in self.receipts if r["role"] in required)

    def issue(self, slot, role, data, actor=None):
        role_spec(role)
        validate(ROLES[role][1], data)
        need(not self.cancelled, "withdrawn")
        need(type(slot) is str and 1 <= len(slot) <= 32 and slot.isascii())
        need(slot == role or (role == "skills" and slot == "step-" + str(data["threshold"])), "role slot")
        self.check_context()
        actor = role if actor is None else actor
        need(type(actor) is str and actor.isidentifier() and actor.isascii())
        need(actor != "requester", "requester conflict")
        raw = encode(data)
        prior = self.grants.get(slot)
        if prior:
            need((prior.actor, prior.role, prior.data) == (actor, role, raw), "assignment collision")
            self.check(prior)
            return prior
        incompatible = ({"solver", "verifier", "governance"},
                        {"blind_audit", "blind_match", "blind_broker"},
                        {"predictor", "solver"}, {"methods", "governance", "verifier"})
        for g in self.grants.values():
            need((g.role, g.data) != (role, raw), "duplicate under new slot")
            if actor == g.actor and role != g.role:
                need(not any({role, g.role} <= group for group in incompatible), "reviewer conflict")
        grant = Grant(slot, role, actor, self.context, raw, self.lineage(role, data))
        self.grants[slot] = grant
        return grant

    def check_context(self):
        need(pin([self.pins, self.mode]) == self.context == pin([binding(), self.mode]), "stale binding")

        need(pin(self.receipts) == self._journal_pin and len(self.cache) == len(self.receipts),
             "receipt drift")
        for row in self.receipts:
            handle = self.grants.get(row["slot"])
            cached = self.cache.get(row["slot"])
            need(handle is not None and handle.context == self.context and handle.role == row["role"]
                 and pin(parse(handle.data)) == row["input"] and type(cached) is bytes
                 and hashlib.sha256(cached).hexdigest() == row["return"], "settlement drift")

    def check(self, grant):
        need(type(grant) is Grant and self.grants.get(grant.slot) is grant, "unissued grant")
        need(not self.cancelled, "withdrawn")
        self.check_context()
        need(grant.parents == self.lineage(grant.role, parse(grant.data)), "stale parents")

    def withdraw(self, grant):
        self.check(grant)
        self.cancelled.add(grant.slot)

    def execute(self, grant):
        self.check(grant)
        slot, role = grant.slot, grant.role
        if slot in self.cache:
            return parse(self.cache[slot])
        need(slot not in self.attempted, "unsettled attempt")
        need(len(self.attempted) < self.pins["max_starts"], "start cap")
        self.attempted.add(slot)
        frame = {"role": role, "contract": self.pins["roles"][role], "input": parse(grant.data)}
        result = isolated(frame, self.pins["worker"])
        self.check(grant)
        validate(ROLES[role][2], result)
        if role == "verifier":
            observed = parse(grant.data)
            controls = [[1, observed["low"]], [4, observed["high"]]]
            correct = (pin(controls) == self.pins["controls"] and
                       observed["total"] == sum(range(1, observed["n"] + 1)))
            need(result["checked"] is correct, "verifier disagreement")
        self.cache[slot] = encode(result)
        self.receipts.append({"role": role, "slot": slot, "contract": frame["contract"],
                              "input": pin(frame["input"]), "return": pin(result),
                              "context": self.context, "parents": list(grant.parents)})
        self._journal_pin = pin(self.receipts)
        return result

    def run(self, role, data):
        return self.execute(self.issue(role, role, data))


def proposals(session, limit=3):
    """Recursive proposals use development controls only, then one untouched toy check."""
    need(type(limit) is int and 1 <= limit <= 4, "depth limit")
    development = [(0, False), (2, False), (4, True), (6, True)]
    check = [(1, False), (3, False), (5, True), (7, True)]
    trail = []

    def errors(threshold, cases):
        return sum((x >= 2 * threshold) != expected for x, expected in cases)

    def visit(current, remaining):
        if remaining == 0:
            return current
        grant = session.issue("step-" + str(current), "skills", {"threshold": current})
        candidate = session.execute(grant)["candidate"]
        old, new = errors(current, development), errors(candidate, development)
        trail.append({"from": current, "candidate": candidate, "old_errors": old, "new_errors": new})
        if new >= old:
            return current
        return visit(candidate, remaining - 1)

    chosen = visit(0, limit)
    return {"trials": trail, "proposal": chosen, "toy_check_errors": errors(chosen, check),
            "policy_changed": False}


def demonstrate(response=None, adapter="local-operator", cooperative=False):
    s = Session(adapter, cooperative, response=response)
    choice = s.mode["transfer"]
    quota = s.run("coordinator", {"remaining": 1, "overlap": False})
    need(quota["grant"], "quota")
    source = s.run("paper_forensics", {"revision": 1, "anchor": 1})
    lead = s.run("discovery", {**source, "witness": False})
    known = s.run("taxonomy", {"axes": AXES})
    graph = s.run("projector", {"graph": GRAPH})
    audit = s.run("blind_audit", graph)
    # An operator can veto a proposal. It cannot override the independent guard.
    match = s.run("blind_match", graph)
    broker = s.run("blind_broker", {**audit, "transfer": choice and match["transfer"]})
    plan = s.run("methods", {**lead, **known, **broker})
    s.run("predictor", plan)
    summary = {"synthetic": True, "adapter": adapter, "context": s.context, "pins": s.pins,
               "receipts": s.receipts, "grade": None, "admissions": 0, "model_calls": 0,
               "proposal_input_digest": pin([adapter, choice]), "cooperative": cooperative}
    if not plan["ready"]:
        return {**summary, "state": "held"}
    task = {"n": 10}
    candidate = s.run("solver", task)
    verdict = s.run("verifier", {**task, **candidate})
    feedback = s.run("feedback", {**verdict, "cooperate": cooperative, "width": 2})
    counts = s.run("analytics", {"flags": [verdict["checked"]]})
    decision = s.run("governance", {**verdict, **plan})
    return {**summary, "state": "review" if decision["refer"] else "held",
            "artifact": candidate, "verification": verdict, "counts": counts,
            "suggested_width": feedback["width"], "development": proposals(s)}

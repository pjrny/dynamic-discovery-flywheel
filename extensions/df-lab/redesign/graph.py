"""Typed synthetic dependency graph and a two-party commit/reveal barrier."""
from dataclasses import dataclass
from hashlib import sha256
import json
import secrets

VERSION = "typed-dag/0.1.0"
RULES = "closed-review/1"
REGISTRY = ("premise", "control", "square", "add")


class Rejected(ValueError):
    pass


def check(ok, code):
    if not ok:
        raise Rejected(code)


def digest(data):
    return sha256(json.dumps(data, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()).hexdigest()


@dataclass(frozen=True)
class Node:
    code: int
    kind: str
    parents: tuple[int, ...] = ()
    argument: int | None = None
    ticks: int = 1


@dataclass(frozen=True)
class Graph:
    nodes: tuple[Node, ...]

    def __post_init__(self):
        ns = self.nodes
        check(type(ns) is tuple and 4 <= len(ns) <= 64, "graph size")
        seen = set()
        for i, n in enumerate(ns):
            check(type(n) is Node and type(n.code) is int and n.code == i, "duplicate or missing node")
            check(type(n.kind) is str and n.kind in REGISTRY, "unknown kind")
            check(type(n.ticks) is int and 1 <= n.ticks <= 32, "duration")
            check(type(n.parents) is tuple and all(type(p) is int and 0 <= p < i for p in n.parents),
                  "cycle or missing prerequisite")
            check(len(set(n.parents)) == len(n.parents), "duplicate edge")
            if i < 2:
                check(n.kind == REGISTRY[i] and not n.parents and n.argument is None and n.ticks == 1,
                      "gate substitution")
            elif n.kind == "square":
                check(n.parents == (0, 1), "missing gate")
                check(type(n.argument) is int and 1 <= n.argument <= 1024, "input")
            else:
                check(n.kind == "add" and n.argument is None and 2 <= len(n.parents) <= 8 and
                      min(n.parents) >= 2, "invalid reduction")
                check(seen.isdisjoint(n.parents), "double counted contribution")
                seen.update(n.parents)
        check(seen == set(range(2, len(ns) - 1)), "orphaned work")

    @property
    def science(self):
        return digest([(n.code, n.kind, n.parents, n.argument) for n in self.nodes])

    @property
    def costs(self):
        return digest([n.ticks for n in self.nodes])

    def tails(self):
        """Remaining weighted path to the root, used for scheduling only."""
        heights = [n.ticks for n in self.nodes]
        for n in reversed(self.nodes[2:]):
            for p in n.parents:
                heights[p] = max(heights[p], self.nodes[p].ticks + heights[n.code])
        return heights


def packet(node, checked):
    check(node.kind in ("square", "add") and all(p in checked for p in node.parents), "unmet prerequisite")
    values = (node.argument,) if node.kind == "square" else tuple(checked[p] for p in node.parents)
    return (node.kind, values)


def validate_packet(p):
    check(type(p) is tuple and len(p) == 2 and p[0] in ("square", "add") and type(p[1]) is tuple,
          "closed packet")
    kind, values = p
    check(len(values) == 1 if kind == "square" else 2 <= len(values) <= 8, "operand count")
    limit = 1024 if kind == "square" else 64 * 1024**2
    check(all(type(v) is int and 1 <= v <= limit for v in values), "operand bounds")


def valid_response(value):
    check(value is None or (type(value) is int and 1 <= value <= 64 * 1024**2), "untyped response")


class Barrier:
    """Two opaque, process-local seats. No peer can read an early answer via this API."""

    def __init__(self, payload, first, second):
        validate_packet(payload)
        check(type(first) is object and type(second) is object and first is not second, "peer conflict")
        self._payload = payload
        self._seats = (first, second)
        self._salt = {p: secrets.token_hex(16) for p in self._seats}
        self._commits = {}
        self._answers = {}
        self._withdrawn = False

    def _allowed(self, seat):
        check(not self._withdrawn and any(seat is p for p in self._seats), "inactive seat")

    def invitation(self, seat):
        self._allowed(seat)
        return self._salt[seat], self._payload

    @staticmethod
    def commitment(invitation, value, nonce):
        valid_response(value)
        check(type(nonce) is bytes and len(nonce) == 16, "invalid blind")
        return digest([invitation, value, nonce.hex()])

    def commit(self, seat, fingerprint):
        self._allowed(seat)
        check(type(fingerprint) is str and len(fingerprint) == 64 and
              all(c in "0123456789abcdef" for c in fingerprint), "invalid commitment")
        check(self._commits.get(seat, fingerprint) == fingerprint, "commit collision")
        self._commits[seat] = fingerprint

    def reveal(self, seat, value, nonce):
        self._allowed(seat)
        check(len(self._commits) == 2, "early reveal")
        check(self.commitment(self.invitation(seat), value, nonce) == self._commits[seat], "stale reveal")
        self._answers[seat] = value

    def withdraw(self):
        self._withdrawn = True

    def decide(self):
        check(not self._withdrawn and len(self._answers) == 2, "sealed")
        a, b = (self._answers[p] for p in self._seats)
        if a is None or b is None:
            return "abstain", None
        if a != b:
            return "dissent", None
        kind, values = self._payload
        target = pow(values[0], 2) if kind == "square" else sum(values)
        return ("checked", a) if a == target else ("invalid", None)

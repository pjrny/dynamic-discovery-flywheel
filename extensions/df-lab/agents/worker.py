"""Small, fixed synthetic operations. Every worker accepts one closed JSON frame."""
import hashlib
import json
import sys

LIMIT = 4096
REVISION = "1.0.0"
REGISTRY = {"A1": ("V1", "V2"), "A2": ("V3",)}
ADAPTERS = ("local-operator", "structural", "abstain")
# Brief, input fields, output fields. No field accepts free text.
ROLES = {
    "coordinator": ("Allow one fresh synthetic request inside the local test quota.",
                    "remaining:count overlap:flag", "grant:flag"),
    "paper_forensics": ("Check the section anchor against the supplied revision.",
                        "revision:num anchor:num", "anchored:flag"),
    "discovery": ("Check for a missing witness on this anchored request.",
                  "anchored:flag witness:flag", "lead:flag"),
    "taxonomy": ("Hold unknown axis values. Do not merge duplicate axes.",
                 "axes:axes", "known:flag"),
    "projector": ("Check node and relation handles before blind use.",
                  "graph:graph", "graph:graph"),
    "blind_audit": ("Inspect R1 dependencies for a missing R2 check or a cycle.",
                    "graph:graph", "gap:flag"),
    "blind_match": ("Propose a forward test only if an R1 target has an R2 check.",
                    "graph:graph", "transfer:flag"),
    "blind_broker": ("Request a test only when both independent reviews permit it.",
                     "gap:flag transfer:flag", "request:flag"),
    "methods": ("Hold an unreviewed or unmapped method.",
                "request:flag known:flag lead:flag", "ready:flag"),
    "predictor": ("Commit whether the task has a usable plan before calculation.",
                  "ready:flag", "expects_artifact:flag"),
    "solver": ("Compute the inclusive sum of integers from 1 through n. Check 1 and 4.",
               "n:num", "total:total low:total high:total"),
    "verifier": ("Reconstruct the finite sum by a different formula and check both anchors.",
                 "n:num total:total low:total high:total", "checked:flag"),
    "feedback": ("Recommend a bounded width for eligible cooperative work only.",
                 "checked:flag cooperate:flag width:num", "width:num"),
    "analytics": ("Report counts without assigning a grade.",
                  "flags:flags", "count:num passed:count"),
    "governance": ("Only refer checked and controlled work to private review.",
                   "checked:flag ready:flag", "refer:flag"),
    "skills": ("Propose the next bounded threshold on development data only.",
               "threshold:step", "candidate:step"),
}


class Hold(ValueError):
    """An untrusted input failed a required boundary check."""


def need(ok, reason="invalid frame"):
    if not ok:
        raise Hold(reason)


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def pin(obj):
    return hashlib.sha256(encode(obj)).hexdigest()


def parse(raw):
    def unique(pairs):
        need(len(pairs) == len(dict(pairs)), "duplicate field")
        return dict(pairs)

    need(len(raw) <= LIMIT, "oversize")
    try:
        return json.loads(raw.decode("ascii"), object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise Hold("invalid JSON") from None


def role_spec(role):
    need(type(role) is str and role in ROLES)
    text, fields, result = ROLES[role]
    brief = {"role": role, "revision": REVISION, "task": text}
    capability = {"role": role, "revision": REVISION, "input": fields, "output": result,
                  "files": False, "network": False, "admit": False}
    return {"brief": brief, "brief_pin": pin(brief), "rules": capability, "rules_pin": pin(capability)}


def handle(value, prefix):
    return type(value) is str and len(value) == 2 and value[0] == prefix and value[1] in "12345678"


def graph_check(graph):
    need(type(graph) is dict and set(graph) == {"nodes", "edges"})
    nodes, edges = graph["nodes"], graph["edges"]
    need(type(nodes) is list and 1 <= len(nodes) <= 8 and
         all(handle(x, "N") for x in nodes) and len(set(nodes)) == len(nodes), "node collision")
    need(type(edges) is list and len(edges) <= 16)
    for edge in edges:
        need(type(edge) is list and len(edge) == 3)
        u, rel, v = edge
        need(u in nodes and v in nodes and u != v and rel in ("R1", "R2"), "bad relation")
    need(len(set(map(tuple, edges))) == len(edges), "edge collision")


def validate(schema, data):
    spec = dict(x.split(":") for x in schema.split())
    need(type(data) is dict and set(data) == set(spec), "field allowlist")
    for key, kind in spec.items():
        v = data[key]
        if kind == "graph":
            graph_check(v)
        elif kind == "axes":
            need(type(v) is list and 1 <= len(v) <= 8)
            for pair in v:
                need(type(pair) is list and len(pair) == 2 and handle(pair[0], "A") and handle(pair[1], "V"))
            need(len(set(x[0] for x in v)) == len(v), "axis collision")
        elif kind == "flag":
            need(type(v) is bool)
        elif kind == "flags":
            need(type(v) is list and 1 <= len(v) <= 32 and all(type(t) is bool for t in v))
        else:
            lo, hi = {"num": (1, 32), "count": (0, 32), "total": (0, 528), "step": (0, 4)}[kind]
            need(type(v) is int and lo <= v <= hi, "out of range")


def review_graph(role, graph):
    required = [(a, b) for a, r, b in graph["edges"] if r == "R1"]
    tested = {b for _, r, b in graph["edges"] if r == "R2"}
    if role == "blind_match":
        return {"transfer": any(b in tested for a, b in required)}

    def cycle(node, path):
        return node in path or any(cycle(b, path | {node}) for a, b in required if a == node)

    return {"gap": any(b not in tested or cycle(a, set()) for a, b in required)}


def operation(role, p):
    match role:
        case "coordinator":
            return {"grant": p["remaining"] > 0 and not p["overlap"]}
        case "paper_forensics":
            return {"anchored": p["revision"] == p["anchor"]}
        case "discovery":
            return {"lead": p["anchored"] and not p["witness"]}
        case "taxonomy":
            return {"known": all(v in REGISTRY.get(a, ()) for a, v in p["axes"])}
        case "projector":
            g = p["graph"]
            aliases = {node: "N" + str(i + 1) for i, node in enumerate(g["nodes"])}
            return {"graph": {"nodes": list(aliases.values()),
                              "edges": [[aliases[u], r, aliases[v]] for u, r, v in g["edges"]]}}
        case "blind_audit" | "blind_match":
            return review_graph(role, p["graph"])
        case "blind_broker":
            return {"request": not p["gap"] and p["transfer"]}
        case "methods":
            return {"ready": all(p.values())}
        case "predictor":
            return {"expects_artifact": p["ready"]}
        case "solver":
            def solve(n):
                return sum(range(1, n + 1))
            return {"total": solve(p["n"]), "low": solve(1), "high": solve(4)}
        case "verifier":
            n = p["n"]
            return {"checked": p["low"] == 1 and p["high"] == 10 and 2 * p["total"] == n * (n + 1)}
        case "feedback":
            return {"width": min(32, 2 * p["width"]) if p["checked"] and p["cooperate"] else p["width"]}
        case "analytics":
            return {"count": len(p["flags"]), "passed": sum(p["flags"])}
        case "governance":
            return {"refer": p["checked"] and p["ready"]}
        case "skills":
            return {"candidate": min(4, p["threshold"] + 1)}
    raise Hold("unknown role")


def deny_io(event, args):
    if event == "open" or event.startswith(("socket.", "os.", "subprocess.", "ctypes.", "import")):
        raise Hold("worker IO denied")


def worker():
    sys.addaudithook(deny_io)
    msg = parse(sys.stdin.buffer.read(LIMIT + 1))
    need(type(msg) is dict and set(msg) == {"role", "contract", "input"})
    role, data = msg["role"], msg["input"]
    need(pin(role_spec(role)) == msg["contract"], "role mismatch")
    validate(ROLES[role][1], data)
    result = operation(role, data)
    validate(ROLES[role][2], result)
    sys.stdout.buffer.write(encode(result))


if __name__ == "__main__":
    try:
        worker()
    except Exception:
        sys.exit(2)

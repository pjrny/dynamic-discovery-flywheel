"""In-process event simulation. Work and elapsed counters use synthetic ticks."""
from dataclasses import dataclass
import secrets

from .graph import Barrier, Graph, Node, check, digest, packet

POLICIES = ("fifo", "short", "tail")
FAULTS = ("dissent", "abstain", "shared_error")


@dataclass(frozen=True)
class Fixture:
    graph: Graph
    lane_delay: int = 0


def fixture(start, costs, delay=0):
    """Six leaves, two partial sums and a final sum. Gate 0 is premise, 1 is control."""
    check(type(start) is int and len(costs) == 6, "fixture")
    leaves = tuple(Node(i + 2, "square", (0, 1), start + i, ticks) for i, ticks in enumerate(costs))
    return Fixture(Graph((Node(0, "premise"), Node(1, "control"), *leaves,
                          Node(8, "add", (2, 3, 4)), Node(9, "add", (5, 6, 7)), Node(10, "add", (8, 9)))), delay)


def pair(payload, fault=None):
    """Local arithmetic routines only. No model or process transport."""
    seats = object(), object()
    barrier = Barrier(payload, *seats)
    sealed = []
    for i, seat in enumerate(seats):
        invitation = barrier.invitation(seat)
        kind, values = invitation[1]
        if kind == "square":
            x = values[0]
            answer = x * x if i == 0 else sum(x for _ in range(x))
        else:
            answer = sum(values if i == 0 else reversed(values))
        if fault == "shared_error" or (fault == "dissent" and i == 1):
            answer += 1
        if fault == "abstain" and i == 1:
            answer = None
        nonce = secrets.token_bytes(16)
        barrier.commit(seat, barrier.commitment(invitation, answer, nonce))
        sealed.append((seat, answer, nonce))
    for seat, answer, nonce in sealed:
        barrier.reveal(seat, answer, nonce)
    return barrier.decide()


def simulate(case, policy, *, cap=512, premise=True, control=49, fault=None):
    """Rebuild only ready-queue priorities at completion and lane availability events."""
    check(type(case) is Fixture and type(case.graph) is Graph, "fixture required")
    check(type(case.lane_delay) is int and 0 <= case.lane_delay <= 32, "delay")
    check(policy in POLICIES and type(cap) is int and 0 <= cap <= 4096, "invalid plan")
    graph = case.graph
    if fault is not None:
        check(type(fault) is tuple and len(fault) == 2 and type(fault[0]) is int and
              2 <= fault[0] < len(graph.nodes) and fault[1] in FAULTS, "invalid test fault")
    ready_after = [0, case.lane_delay]
    heights = graph.tails()
    pending = set(range(2, len(graph.nodes)))
    checked, flight, blocked, events = {}, {}, {}, []
    now = settled = reserved = max_reserved = 0
    stop = None
    if premise is not True:
        stop = "missing_premise"
    elif type(control) is not int or control != 7 * 7:
        stop = "failed_control"
    else:
        checked = {0: True, 1: True}

    def priority(code):
        weight = {"fifo": 0, "tail": -heights[code], "short": graph.nodes[code].ticks}[policy]
        return weight, code

    while True:
        # Returns replace reservations exactly once. A failure blocks descendants only.
        for lane, (end, code, charge) in list(flight.items()):
            if end != now:
                continue
            del flight[lane]
            reserved -= charge
            settled += charge
            injection = fault[1] if fault and fault[0] == code else None
            state, value = pair(packet(graph.nodes[code], checked), injection)
            if state == "checked":
                checked[code] = value
            else:
                blocked[code] = state
            events.append((now, state, code, lane))
        for lane, start in enumerate(ready_after):
            if stop or start > now or lane in flight:
                continue
            eligible = [i for i in pending if all(p in checked for p in graph.nodes[i].parents)]
            if not eligible:
                break
            code = min(eligible, key=priority)
            span = graph.nodes[code].ticks
            charge = 2 * span
            if settled + reserved + charge > cap:
                stop = "incomplete_budget"
                events.append((now, stop, code, lane))
                break
            pending.remove(code)
            reserved += charge
            max_reserved = max(max_reserved, reserved)
            flight[lane] = (now + span, code, charge)
            events.append((now, "reserve", code, lane))
        if not flight:
            break
        wake = [end for end, _, _ in flight.values()]
        if not stop and pending:
            wake.extend(x for x in ready_after if x > now)
        now = min(wake)

    root = len(graph.nodes) - 1
    outputs = {k: v for k, v in checked.items() if k >= 2}
    check(reserved == 0 and settled <= cap, "reservation invariant")
    check(len(outputs) + len(blocked) + len(pending) == len(graph.nodes) - 2, "partition")
    state = stop or ("checked" if root in outputs else "held")
    return {"state": state, "science": graph.science, "schedule": digest([graph.costs, case.lane_delay, policy, cap]),
            "elapsed_ticks": now, "work_ticks": settled, "peak_reserved": max_reserved,
            "checked": outputs, "blocked": blocked, "pending": sorted(pending),
            "result": outputs.get(root), "events": events, "grade": None}

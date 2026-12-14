"""Test data only. The generated log cannot attest to any real process."""
from copy import deepcopy
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import meter


def fixture(plan, trust, manifests):
    """Produce deterministic synthetic observations independently of the reveal."""
    registration = trust["registration"]
    arms = {}
    clock = 100
    for role in meter.ROLES:
        arm = plan["arms"][role]
        logs = []
        for task, slot in zip(plan["cases"], manifests[role]["slots"], strict=True):
            case, context = slot["case"], slot["context"]
            events = []
            cursor = 0
            predecessor = None
            for j, item in enumerate(slot["attempts"]):
                if j:
                    clock += plan["limits"]["cooldown_ms"]
                status = item["status"]
                end, control, value = cursor, None, None
                if status == "checked":
                    end, control, value = meter.UNITS, True, slot["artifact"]
                elif status in meter.RETRY:
                    end, control = cursor + 1, True
                elif status == "failed_control":
                    control = False
                # The fixture deliberately allows CPU to exceed single-lane wall time.
                rec = dict(request=meter.request(registration, arm["run"], case, context, j, predecessor),
                           fence=item["fence"], terminal=item["delivery"], state=status,
                           worker_terminal=True, actual_result=value, controls=task["work"][role]["controls"],
                           control=control, begin=cursor, end=end, start_ms=clock,
                           stop_ms=clock+2, cpu_ms=3, solver_ms=2, external_micros=0)
                predecessor = rec["checkpoint"] = meter.checkpoint(rec, predecessor)
                events.append(rec)
                cursor, clock = end, rec["stop_ms"]
            logs.append(dict(case=case, context=context, state=slot["state"], attempts=events))
        arms[role] = logs
    return dict(schema=meter.SCHEMA, registration=registration, arms=arms)


def suite():
    import test_closed
    from taxonomy import pin, require
    plan, trust, manifests = test_closed.fixture(interrupt=True)[:3]
    data = fixture(plan, trust, manifests)
    root = pin(data)
    summary = meter.verify(plan, trust, manifests, data, root)
    require(summary["partial"] == 6 and summary["retries"] == 3 and
            summary["delivery_unknown"] == summary["no_delivery"] == 1 and
            summary["elapsed_ms"] == 2 * summary["attempts"] and
            summary["cpu_ms"] == 3 * summary["attempts"], "meter fixture")
    passed = ["meter.positive_partial_resume"]

    def reject(label, change, rehash=True):
        # Re-anchoring exercises semantic consistency as well as integrity.
        logs, slots = deepcopy(data), deepcopy(manifests)
        change(logs["arms"], slots)
        try:
            meter.verify(plan, trust, slots, logs, pin(logs) if rehash else root)
        except ValueError:
            passed.append("meter." + label)
        else:
            raise AssertionError("missed " + label)

    def first(log):
        return log["reference"][0]["attempts"]

    def attempt(m):
        return m["reference"]["slots"][0]["attempts"]

    def terminal(log, status):
        return next(s for s in log["candidate"] if s["state"] == status)["attempts"][-1]

    reject("untrusted_shift", lambda l,m: first(l)[0].update(start_ms=101), False)
    reject("missing_slot", lambda l,m: l["candidate"].pop())
    reject("omitted_attempt", lambda l,m: first(l).pop())
    reject("changed_case", lambda l,m: l["reference"][0].update(case=pin("other")))
    reject("cross_run", lambda l,m: first(l)[0].update(request=pin("foreign")))
    reject("invented_fence", lambda l,m: first(l)[0].update(fence=pin("foreign")))
    reject("terminal_swap", lambda l,m: first(l)[0].update(terminal=first(l)[1]["terminal"]))
    reject("false_terminal", lambda l,m: first(l)[0].update(worker_terminal=1))
    reject("control_lost", lambda l,m: first(l)[0].update(control=None))
    reject("control_pin", lambda l,m: first(l)[0].update(controls=pin("stale")))
    reject("failure_recast", lambda l,m: terminal(l,"failed_control").update(control=True))
    for status in ("delivery_unknown", "no_delivery"):
        reject(status + "_artifact", lambda l,m: terminal(l,status).update(actual_result=pin("leak")))
    reject("missing_artifact", lambda l,m: first(l)[1].update(actual_result=None))
    reject("changed_charge", lambda l,m: attempt(m)[1].update(cpu_ms=0))
    reject("bad_time_type", lambda l,m: first(l)[1].update(stop_ms=True))
    reject("unfunded_spend", lambda l,m: first(l)[1].update(external_micros=1))
    reject("elapsed_disagreement", lambda l,m: first(l)[0].update(stop_ms=101))
    reject("impossible_single_lane", lambda l,m: (
        first(l)[1].update(solver_ms=3), attempt(m)[1].update(solver_ms=3)))
    reject("invented_wait", lambda l,m: attempt(m)[1]["recovery"].update(wait_ms=11))
    reject("overlapping_claims", lambda l,m: first(l)[1].update(start_ms=101, stop_ms=103))
    reject("unrelated_remainder", lambda l,m: attempt(m)[1]["recovery"].update(remaining_scope=pin("new")))
    reject("incorrect_prior", lambda l,m: attempt(m)[1]["recovery"].update(prior=pin("new")))
    reject("no_checkpoint", lambda l,m: first(l)[0].pop("checkpoint"))

    def altered_range(l, field, value):
        before, after = first(l)
        after[field] = value
        after["checkpoint"] = meter.checkpoint(after, before["checkpoint"])

    reject("repeated_prefix", lambda l,m: altered_range(l,"begin",0))
    reject("skipped_prefix", lambda l,m: altered_range(l,"begin",2))
    reject("partial_final", lambda l,m: altered_range(l,"end",3))
    reject("too_many_units", lambda l,m: altered_range(l,"end",5))
    return passed


if __name__ == "__main__":
    import json
    print(json.dumps(suite()))

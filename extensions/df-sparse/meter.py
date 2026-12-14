"""Check a separately committed meter log for an endpoint with an exact number of units."""

SCHEMA = "sparse-prefix-meter/2"
ROLES = ("reference", "candidate")
RETRY = {"timeout", "model_throttle", "ssd_throttle"}
EMPTY = {"blocked", "withdrawn", "budget_stop", "unsupported"}
STOPS = RETRY | EMPTY | {"failed_control", "error", "no_delivery", "delivery_unknown"}
AXES = ("elapsed_ms", "cpu_ms", "solver_ms")


def _need(ok, reason):
    if not ok:
        raise ValueError(reason)


def _shape(x, keys):
    _need(type(x) is dict and x.keys() == set(keys), "meter fields")


def _nat(x):
    _need(type(x) is int and 0 <= x <= 2**53 - 1, "invalid meter count")
    return x


def remaining_scope(case, context, prior_delivery, prior_fence, completed, units):
    """Commit the exact outstanding half-open range, including its predecessor."""
    from taxonomy import pin, valid
    _need(all(valid(h) for h in (case, context, prior_delivery, prior_fence)), "recovery identity")
    _need(_nat(completed) < _nat(units) <= 2**31-1, "no remainder")
    return pin([SCHEMA, "remaining", case, context, prior_delivery, prior_fence,
                [completed, units]])


def request(registration, run, case, context, ordinal, predecessor):
    from taxonomy import pin
    return pin([SCHEMA, "request", registration, run, case, context, ordinal, predecessor])


def checkpoint(record, previous):
    """Bind a verified range to its source, controls, predecessor and terminal record."""
    from taxonomy import pin
    return pin([SCHEMA, "prefix", previous, record["request"], record["fence"],
                record["terminal"], record["controls"], record["control"],
                record["begin"], record["end"], record["state"], record["actual_result"]])


def _verify(plan, trust, manifests, evidence, trusted_root):
    from taxonomy import pin, valid
    _need(valid(trusted_root) and pin(evidence) == trusted_root, "meter root")
    _shape(evidence, ("schema", "registration", "arms"))
    registration = trust["registration"]
    _need(evidence["schema"] == SCHEMA and evidence["registration"] == registration == pin(plan),
          "meter registration")
    _shape(evidence["arms"], ROLES)
    _shape(manifests, ROLES)
    limits = plan["limits"]
    _need(type(plan["cases"]) is list and len(plan["cases"]) == 600, "meter roster")
    shared_case = [0] * 600
    total = {k: 0 for k in AXES}
    seen = set()
    counts = dict(attempts=0, retries=0, checked=0, partial=0, no_delivery=0, delivery_unknown=0)
    for role in ROLES:
        identity = plan["arms"][role]
        manifest = manifests[role]
        metered = evidence["arms"][role]
        slots = manifest["slots"]
        _need(manifest["registration"] == registration and manifest["run"] == identity["run"]
              and manifest["arm"] == identity["arm"] and manifest["closed"] is True
              and _nat(manifest["outstanding"]) == 0, "meter arm closure")
        _need(type(slots) is list and type(metered) is list and len(slots) == len(metered) == 600,
              "meter slot count")
        spent = {k: 0 for k in AXES}
        for i, (task, slot, log) in enumerate(zip(plan["cases"], slots, metered, strict=True)):
            entry = plan["inventory"]["rows"][i]
            if "reason" in entry:
                from enrollment import exclusion
                _need(task == slot == log == exclusion(entry), "excluded meter record")
                continue
            units = _nat(entry["units"])
            _need(0 < units <= 2**31-1, "meter units")
            _shape(log, ("case", "context", "state", "attempts"))
            case, context, state = slot["case"], slot["context"], slot["state"]
            _need(log["case"] == case == task["case"] and log["context"] == context
                  and log["state"] == state and state in STOPS | {"checked"}, "meter slot binding")
            attempts, records = slot["attempts"], log["attempts"]
            _need(type(attempts) is list and type(records) is list
                  and len(records) == len(attempts) <= limits["max_attempts"]
                  and (records or state in EMPTY), "meter inventory")
            used = cursor = 0
            previous = None
            for j, (attempt, rec) in enumerate(zip(attempts, records)):
                _shape(rec, ("request", "fence", "terminal", "state", "worker_terminal", "actual_result",
                             "controls", "control", "begin", "end", "checkpoint", "start_ms", "stop_ms",
                             "cpu_ms", "solver_ms", "external_micros"))
                flag = rec["state"]
                _need(flag == attempt["status"] and (flag == state if j+1 == len(records) else flag in RETRY),
                      "meter status")
                _need(rec["worker_terminal"] is True and rec["terminal"] == attempt["delivery"]
                      and rec["fence"] == attempt["fence"], "unsettled process or mismatched terminal")
                predecessor = previous["checkpoint"] if previous else None
                _need(rec["request"] == request(registration, identity["run"], case, context, j, predecessor),
                      "wrong attempt context")
                for name in ("request", "terminal", "fence", "checkpoint"):
                    h = rec[name]
                    _need(valid(h) and h not in seen, "duplicate or missing meter identity")
                    seen.add(h)

                # One solver lane per process. CPU time may span several threads.
                start, stop = _nat(rec["start_ms"]), _nat(rec["stop_ms"])
                wall = stop - start
                _need(0 < wall == _nat(attempt["elapsed_ms"]) and
                      _nat(rec["solver_ms"]) == _nat(attempt["solver_ms"]) <= wall and
                      _nat(rec["cpu_ms"]) == _nat(attempt["cpu_ms"]) and
                      _nat(rec["external_micros"]) == _nat(attempt["external_micros"]) == 0,
                      "meter charge mismatch")
                for key in AXES:
                    spent[key] += attempt[key]
                used += wall
                shared_case[i] += wall
                _need(shared_case[i] <= limits["shared_case_ms"], "shared case limit")
                _need(used <= limits["per_case_ms"], "meter case limit")

                proof = attempt["recovery"]
                if previous:
                    _shape(proof, ("prior", "fence", "cleared", "wait_ms", "remaining_scope"))
                    elapsed = start - previous["stop_ms"]
                    _need(previous["state"] in RETRY and previous["control"] is True and
                          proof["prior"] == previous["terminal"] and proof["fence"] == previous["fence"]
                          and proof["cleared"] is True and
                          limits["cooldown_ms"] <= _nat(proof["wait_ms"]) == elapsed,
                          "unverified retry or cooldown")
                    _need(proof["remaining_scope"] == remaining_scope(
                        case, context, previous["terminal"], previous["fence"], cursor, units), "wrong remainder")
                    counts["retries"] += 1
                else:
                    _need(proof is None, "orphan retry")

                _need(rec["controls"] == task["work"][role]["controls"], "control binding")
                control = True if flag == "checked" or flag in RETRY else False if flag == "failed_control" else None
                _need(rec["control"] is control, "control status")
                begin, end = _nat(rec["begin"]), _nat(rec["end"])
                _need(begin == cursor <= end <= units and (begin == end or rec["solver_ms"] > 0),
                      "discontinuous or unmetered prefix")
                if flag == "checked":
                    _need(begin < end == units and valid(slot["artifact"]) and
                          rec["actual_result"] == slot["artifact"], "unverified completion")
                    counts["checked"] += 1
                else:
                    _need(rec["actual_result"] is None and end < units and
                          (flag in RETRY or end == begin), "result on held attempt")
                    counts["partial"] += int(end > begin)
                    if flag in ("no_delivery", "delivery_unknown"):
                        counts[flag] += 1
                _need(rec["checkpoint"] == checkpoint(rec, predecessor), "unbound checkpoint")
                cursor, previous = end, rec
                counts["attempts"] += 1
        for key in AXES:
            _need(spent[key] <= limits[key], "meter arm cap")
            total[key] += spent[key]
    _need(all(total[k] <= limits["shared"][k] for k in AXES), "meter shared cap")
    return dict(**counts, **total, external_micros=0)


def verify(plan, trust, manifests, evidence, trusted_root):
    """Supplement registered plan and arm checks before any outcome reveal."""
    try:
        return _verify(plan, trust, manifests, evidence, trusted_root)
    except (KeyError, IndexError, TypeError, OverflowError, RecursionError) as exc:
        raise ValueError("malformed meter evidence") from exc

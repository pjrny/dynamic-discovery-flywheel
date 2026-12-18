"""Read-only DFv1 pool replay. Supply raw LF git blobs as {relative path: bytes}.

collect(files) returns flat tables and a summary. projection(files) returns valid
TOML with the original grouping, precision and comments. Neither writes, imports
the archived updater, admits scores nor chooses work. The alternative grouping
tests sensitivity only. There is no inferred bridge to first-harvest prefixes.
"""
import hashlib
import json
import re
import tomllib
from collections import Counter, defaultdict
from fractions import Fraction as F

REVISION = "ea91f118396c79199bc4e954ff6f593dbc3d37f8"
PINS = {
    "harness/pool_updater.py": "5d8541f8f622f3b93f8dc21fde8f3c59dbd4d07e41e7665db6ca9412f2c2df87",
    "pool/pool.jsonl": "51f51a88a1cd0ee707d80843b4cc8467e28c0c0170aabb24a5b21b93a12debf0",
    "pool/results.jsonl": "60c737517ebd35c8292c373e046efa58ed188cfdbc0c93377ec49e974cfa0fd5",
    "pool/beliefs.toml": "533870ffd294412e3fd4b949e6a16e5d3a40bfc036540a74c2d8de9f4cc9dd1d",
    "pool/queue-ec1.json": "5ab49f49810249a7b21fc98bbca20ab1efda7fceb9c8b35140caa0c91eeb66be",
    "pool/clusters.jsonl": "bc3667c6f70e57c1363843f7fa5019c7d2e59e57d573a59996d0447a7d0a0106",
    "pool/README.md": "fa96782bcd6fc2065b54aafeba50b029492a3c6ca40ccbe906cff9fa3ccf5007",
    "docs/risk-reward-layer.md": "370a7a9ea19991ae03629ae653ee2ef7bec7fb4cad3335a840c3418ea8061f3d",
    "docs/expansion-sweep-plan.md": "03c497742380bb9a5bfbd61fab95c4dfd3cb6e6a2d427e4d30321bb21f9aa4e2",
    "docs/meta-metric-spec.md": "74fe8d92d033bb824aba4a19dcc2ae4f4cca5cc02bd1f827d64007c76c61fadc",
}
REQUIRED = tuple(PINS)[:6]
OPTIONAL = tuple(PINS)[6:]
UPDATER, POOL, EVENTS, VIEW, QUEUE, CLUSTERS = REQUIRED
PROJECTION_SHA256 = "062ef730ce8385282ef981fce9d8893d21eef080d47744a42c622bafeb3497c4"
BARE, QUOTED = b'[fertility.?]', b'[fertility."?"]'
AREAS = ("number theory", "combinatorics", "graph theory", "geometry & topology",
         "algebra & analysis", "probability & CS theory")


def _check(ok, reason):
    if not ok:
        raise ValueError(reason)


def _sha(blob):
    return hashlib.sha256(blob).hexdigest()


def _pinned(files):
    for path in REQUIRED + tuple(k for k in OPTIONAL if k in files):
        blob = files.get(path)
        _check(type(blob) is bytes and _sha(blob) == PINS[path], "missing or wrong pin: " + path)


def projection(files):
    """Quote the sole illegal key. No values or membership assignments change."""
    _pinned(files)
    raw = files[VIEW]
    _check(raw.splitlines()[4] == BARE and raw.count(BARE) == 1, "unexpected TOML layout")
    try:
        tomllib.loads(raw.decode())
    except tomllib.TOMLDecodeError:
        pass
    else:
        raise ValueError("expected strict rejection of bare question mark")
    result = raw.replace(BARE, QUOTED)
    _check(_sha(result) == PROJECTION_SHA256 and result.replace(QUOTED, BARE) == raw,
           "projection changed more than key syntax")
    strict = tomllib.loads(result.decode())
    _check(set(strict) == {"fertility", "entries"} and "?" in strict["fertility"],
           "projection key mismatch")
    return result


def _rows(blob):
    return [json.loads(line) for line in blob.splitlines() if line.strip()]


# risk-reward-layer §2. Store exact alpha and total mass, derive beta.
def _initial(row):
    grade = int(row["difficulty"][1:]) - 1
    return F({"A": 8 - grade, "B": 6 - grade, "C": 3}[row["tier"]], 2), 10


def _mean(state):
    return F(state[0], state[1])


def _add(state, weight, quality):
    return state[0] + weight * quality, state[1] + weight


def _prefix(eid):
    prefix = re.match("[A-Za-z]+", eid)
    return prefix[0] if prefix else "?"


def _area(eid):
    # pool/README.md lines 10-20. These are harvest areas, not evaluator families.
    return AREAS[(int(eid) - 301) // 50] if eid.isdigit() else _prefix(eid)


def _cheapness(mode):
    mode = mode.lower()
    if "in-house" in mode:
        return 3.0
    existing = ("off-the-shelf", "existing program", "tooling exists", "programmes exist",
                "programs exist", "sat ", "sat/", "(sat", "standard evaluator", "class tooling",
                "existing computational", "existing factorisation", "existing tables")
    if any(token in mode for token in existing):
        return 2.5
    if "buildable" in mode:
        return 2.0
    return 1.8 if "search" in mode or "computation" in mode else 1.5


def _queue(pool, counts):
    # expansion-sweep-plan §3 and updater. "swept" means a logged row, even NOT-RUN.
    result = []
    for eid, p in pool.items():
        if p["tier"] == "B":
            d = p["difficulty"]
            leap = {"D1": 2, "D2": 3, "D3": 4, "D4": 2}[d]
            cheap = _cheapness(p["sweep_mode"])
            bonus = 0.5 if p["sectors"] and p["sectors"] != ["open"] else 0.0
            result.append(dict(id=eid, priority=leap * cheap + bonus, leap=leap,
                               cheapness=cheap, sector_bonus=bonus, difficulty=d,
                               swept=counts[eid] > 0))
    return sorted(result, key=lambda row: (-row["priority"], row["id"]))


def _prior_replay(pool, ledger):
    states = {eid: _initial(row) for eid, row in pool.items()}
    counts, audit = Counter(), []
    for line, ev in enumerate(ledger, 1):
        eid = ev["entry"]
        before = _mean(states[eid])
        initial = _mean(_initial(pool[eid]))
        logged = F(str(ev["prior_mean"]))
        # The diagnostic follows append order. A pre-registered prior may be
        # fixed at intake. Never replace it with a sequential estimate.
        audit.append(dict(line=line, id=eid, date=ev["date"], batch=ev["batch"],
                          gate=ev["gate"], prior_events=counts[eid], reading=ev["reading"],
                          recorded_w=ev["w"], recorded_q=ev["q"], prior_mean=ev["prior_mean"],
                          initial_mean=float(initial), before_mean=float(before),
                          logged_minus_before=float(logged - before),
                          matches_initial=logged == initial, matches_before=logged == before))
        states[eid] = _add(states[eid], ev["w"], F(str(ev["q"])))
        counts[eid] += 1
    return states, counts, audit


def _fertility(pool, states, counts, grouping, label):
    # Aggregate final increments from each entry once. Exact rationals keep
    # equality and boundary comparisons independent of addition order.
    groups = defaultdict(list)
    for eid in pool:
        groups[grouping(eid)].append(eid)
    values, rows = {}, []
    for key, members in sorted(groups.items()):
        weight = sum(states[i][1] - 10 for i in members)
        gained = sum(states[i][0] - _initial(pool[i])[0] for i in members)
        alpha = 2 + F(3, 10) * gained
        total = 10 + F(3, 10) * weight
        values[key] = alpha / total
        rows.append(dict(view=label, slice=key, ids=len(members),
                         ids_with_events=sum(counts[i] > 0 for i in members),
                         events=sum(counts[i] for i in members), weight=weight,
                         alpha=float(alpha), beta=float(total - alpha),
                         mean=float(values[key]), displayed_mean=round(float(values[key]), 3)))
    return values, rows


def _decision(state, fertility):
    return (7 * _mean(state) + 3 * fertility) / 10


def _ranks(scores):
    """Diagnostic full-pool competition ranks. Exact ties share a rank."""
    distinct = Counter(scores.values())
    result, rank = {}, 1
    for value in sorted(distinct, reverse=True):
        result[value] = rank
        rank += distinct[value]
    return {eid: result[score] for eid, score in scores.items()}


def _rows_matched(actual, expected, where):
    _check(list(actual) == list(expected), where + " membership or order")
    for key, row in expected.items():
        _check(actual[key] == row, f"{where} differs for {key}: {actual[key]} != {row}")


def _tests(files, events, queue, entries):
    # Regression and tamper controls are pure, even under python -O.
    def rejects(bad):
        try:
            projection(bad)
        except ValueError:
            return True
        return False

    guards = {
        "source_changes_rejected": all(rejects({**files, k: files[k] + b"\n"}) for k in PINS if k in files),
        "missing_source_rejected": rejects({k: v for k, v in files.items() if k != EVENTS}),
        "area_boundaries": all(_area(str(301 + 50*i + edge)) == a
                               for i, a in enumerate(AREAS) for edge in (0, 49)),
        "prior_before_update": [ev["line"] for ev in events if not ev["matches_before"]] == list(range(417, 423)),
        "fixed_priors": all(ev["matches_initial"] for ev in events),
        "zero_is_an_event": any(ev["recorded_q"] == 0 and ev["reading"] == "NOT-RUN" for ev in events),
        "unobserved_keeps_prior": all(e["mean"] == e["initial_mean"] for e in entries if not e["events"]),
        "unaffected_prefixes": all(e["area_delta"] == 0 for e in entries if e["slice"] != "?"),
        "membership_totals": sum(e["events"] for e in entries) == len(events),
        "queue_not_run_overlap": sum(e["reading"] == "NOT-RUN" and
                                     e["id"] in {r["id"] for r in queue if r["swept"]}
                                     for e in events) == 5,
        "area_effect_isolated": sum(e["area_delta"] != 0 for e in entries) == 300,
        "ties": _ranks({"x": 2, "y": 2, "z": 1}) == {"x": 1, "y": 1, "z": 3},
        "priority_precedence": [_cheapness(x) for x in ("in-house SAT ", "SAT buildable",
                                "buildable search", "computation", "")] == [3, 2.5, 2, 1.8, 1.5],
        "cohort": (len(entries), len(events), sum(bool(e["events"]) for e in entries), len(queue))
                  == (600, 422, 416, 328),
    }
    _check(all(guards.values()), "failed checks: " + str([k for k, v in guards.items() if not v]))
    return guards


def collect(files):
    """Reconcile the pinned generated views. Hold on any mismatch."""
    compatible = projection(files)
    recorded = tomllib.loads(compatible.decode())
    pool = {p["id"]: p for p in _rows(files[POOL])}
    clusters = {p["id"]: p for p in _rows(files[CLUSTERS])}
    _check(len(pool) == len(clusters) == len(_rows(files[POOL])) == len(_rows(files[CLUSTERS])) == 600
           and pool.keys() == clusters.keys(), "pool/cluster mismatch")
    _check([i for i in pool if _prefix(i) == "?"] == list(map(str, range(301, 601))),
           "numeric membership drift")
    states, counts, audit = _prior_replay(pool, _rows(files[EVENTS]))
    native, slices = _fertility(pool, states, counts, _prefix, "recorded")
    areas, alt = _fertility(pool, states, counts, _area, "area sensitivity")
    _check(len(slices) == 21 and len(alt) == 26, "slice count")
    _rows_matched(recorded["fertility"],
                  {s["slice"]: dict(alpha=s["alpha"], beta=s["beta"], mean=s["displayed_mean"])
                   for s in slices}, "fertility")
    scores = {i: _decision(s, native[_prefix(i)]) for i, s in states.items()}
    alternatives = {i: _decision(s, areas[_area(i)]) for i, s in states.items()}
    ranks, alt_ranks = _ranks(scores), _ranks(alternatives)
    queue = _queue(pool, counts)
    _check(json.dumps(queue, indent=1).encode() == files[QUEUE], "queue byte mismatch")
    index = {q["id"]: n for n, q in enumerate(queue, 1)}
    entries, expected = [], {}
    for i, p in pool.items():
        a, total = states[i]
        own = _mean(states[i])
        score, alt_score = scores[i], alternatives[i]
        expected[i] = dict(alpha=float(a), beta=float(total - a), mean=round(float(own), 3),
                           score=round(float(score), 3), events=counts[i])
        rank = index.get(i)
        q = queue[rank-1] if rank else {}
        entries.append(dict(id=i, tier=p["tier"], difficulty=p["difficulty"],
                            family=clusters[i]["family"], evaluator_status=clusters[i]["evaluator_status"],
                            slice=_prefix(i), area_slice=_area(i), initial_mean=float(_mean(_initial(p))),
                            **expected[i], exact_mean=str(own), exact_score=str(score),
                            area_score=round(float(alt_score), 3), area_exact_score=str(alt_score),
                            area_delta=float(alt_score - score), diagnostic_rank=ranks[i],
                            area_diagnostic_rank=alt_ranks[i], queue_position=rank,
                            priority=q.get("priority"), swept=q.get("swept")))
    _rows_matched(recorded["entries"], expected, "posterior")
    numeric = next(s for s in slices if s["slice"] == "?")
    changes = {i: alternatives[i] - scores[i] for i in scores}
    summary = dict(
        revision=REVISION, ids=len(pool), events=len(audit), ids_with_events=len(counts),
        ids_without_events=len(pool)-len(counts), repeated_ids=sum(v > 1 for v in counts.values()),
        not_run_events=sum(ev["reading"] == "NOT-RUN" for ev in audit),
        prior_initial_mismatches=sum(not ev["matches_initial"] for ev in audit),
        prior_pre_event_mismatches=sum(not ev["matches_before"] for ev in audit),
        recorded_g1_weight_two=sum(ev["gate"] == "G1" and ev["recorded_w"] == 2 for ev in audit),
        prior_scope="Recorded prior vs entry posterior immediately before each row in append order. "
                    "A different value does not establish a forecasting error.",
        archived_toml_parseable=False, projected_toml_parseable=True, projection_sha256=_sha(compatible),
        projection_change="Line 5 only. Quote fertility key '?' without regrouping or rounding.",
        posterior_rows_verified=len(expected), fertility_rows_verified=len(slices),
        tier_b_queue_rows=len(queue), queue_byte_match=True,
        queue_swept=sum(q["swept"] for q in queue),
        queue_swept_not_run=sum(e["id"] in index and e["reading"] == "NOT-RUN" for e in audit),
        numeric_ids=numeric["ids"], numeric_events=numeric["events"],
        numeric_ids_with_events=numeric["ids_with_events"], numeric_fertility=numeric["mean"],
        area_slice_count=len(alt), area_queue_changes=0,
        area_changed_exact=sum(bool(v) for v in changes.values()),
        area_changed_displayed=sum(e["score"] != e["area_score"] for e in entries),
        area_change_without_event=sum(bool(d) and not counts[i] for i, d in changes.items()),
        area_max_abs_delta=float(max(map(abs, changes.values()))),
        area_mean_abs_delta_numeric=float(sum(map(abs, changes.values())) / numeric["ids"]),
        area_rank_changes=sum(ranks[i] != alt_ranks[i] for i in pool),
        area_max_rank_shift=max(abs(ranks[i] - alt_ranks[i]) for i in pool),
        area_scope="Sensitivity only. Split 301-600 into six fresh Beta(2,8) harvest slices "
                   "per pool/README.md lines 10-20. Keep original prefixes. Ranks compare exact "
                   "blended values across the full pool with ties. EC1 priority ignores them. "
                   "Crossings use unrounded values at or above 0.25, 0.30 and 0.45. "
                   "Swept means a recorded event. No inferred execution or governance action.",
    )
    for pct in (25, 30, 45):
        cut = F(pct, 100)
        summary[f"area_cross_up_{pct}"] = sum(scores[i] < cut <= alternatives[i] for i in pool)
        summary[f"area_cross_down_{pct}"] = sum(alternatives[i] < cut <= scores[i] for i in pool)
    tests = _tests(files, audit, queue, entries)
    return dict(summary=summary, entries=entries, slices=slices+[s for s in alt if s["slice"] in AREAS],
                events=audit, queue=queue, tests=tests)

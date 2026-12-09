#!/usr/bin/env python3
"""Pool belief updater + Tier B queue computation (Expanded Cycle 1).

Mirrors harness/belief_updater.py for the 300-entry pool: replays
pool/results.jsonl over per-entry Beta priors (docs/risk-reward-layer.md
§2), with slice-level fertility coupling at lambda = 0.3, and writes the
generated view pool/beliefs.toml. Also computes the Tier B
evaluator-construction queue by the published rule
(docs/expansion-sweep-plan.md §3): priority = leap x cheapness + sector
bonus, and writes pool/queue-ec1.json.

Never hand-edit pool/beliefs.toml; it is a generated view.
"""
import json, os, re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAM = 0.3

PRIORS = {  # (tier, difficulty) -> (alpha, beta)  [PARAM, risk-reward-layer.md §2]
    ("A", "D1"): (4.0, 6.0), ("A", "D2"): (3.5, 6.5), ("A", "D3"): (3.0, 7.0), ("A", "D4"): (2.5, 7.5),
    ("B", "D1"): (3.0, 7.0), ("B", "D2"): (2.5, 7.5), ("B", "D3"): (2.0, 8.0), ("B", "D4"): (1.5, 8.5),
    ("C", "D1"): (1.5, 8.5), ("C", "D2"): (1.5, 8.5), ("C", "D3"): (1.5, 8.5), ("C", "D4"): (1.5, 8.5),
}
FERT0 = (2.0, 8.0)
LEAP = {"D1": 2, "D2": 3, "D3": 4, "D4": 2}

def slice_of(eid):
    m = re.match(r"([A-Za-z]+)", eid)
    return m.group(1) if m else "?"

def cheapness(mode):
    s = mode.lower()
    if "in-house" in s or "evaluator-in-house" in s:
        return 3.0
    if any(k in s for k in ("off-the-shelf", "existing programme", "existing program",
                            "tooling exists", "programmes exist", "programs exist",
                            "sat ", "sat/", "(sat", "standard evaluator", "class tooling",
                            "existing computational", "existing factorisation", "existing tables")):
        return 2.5
    if "buildable" in s:
        return 2.0
    if "search" in s or "computation" in s or "computation" in s:
        return 1.8
    return 1.5

def main():
    pool = [json.loads(l) for l in open(os.path.join(ROOT, "pool", "pool.jsonl")) if l.strip()]
    by_id = {e["id"]: e for e in pool}
    post = {e["id"]: PRIORS[(e["tier"], e["difficulty"])] for e in pool}
    fert = defaultdict(lambda: FERT0)
    for e in pool:
        fert[slice_of(e["id"])] = FERT0
    events = defaultdict(int)
    rfile = os.path.join(ROOT, "pool", "results.jsonl")
    if os.path.exists(rfile):
        for line in open(rfile):
            if not line.strip():
                continue
            ev = json.loads(line)
            eid, q, w = ev["entry"], ev["q"], ev["w"]
            a, b = post[eid]
            post[eid] = (a + w * q, b + w * (1 - q))
            sl = slice_of(eid)
            fa, fb = fert[sl]
            fert[sl] = (fa + LAM * w * q, fb + LAM * w * (1 - q))
            events[eid] += 1
    out = ["# pool/beliefs.toml - GENERATED VIEW by harness/pool_updater.py from pool/results.jsonl.",
           "# Never hand-edit. Priors + coupling: docs/risk-reward-layer.md §2. lambda = 0.3 [PARAM].",
           "# Decision score = 0.7 * entry mean + 0.3 * slice fertility mean.", ""]
    for sl in sorted(fert):
        fa, fb = fert[sl]
        out.append(f"[fertility.{sl}]\nalpha = {fa:.2f}\nbeta = {fb:.2f}\nmean = {fa/(fa+fb):.3f}\n")
    scored = 0
    for e in pool:
        eid = e["id"]
        a, b = post[eid]
        fa, fb = fert[slice_of(eid)]
        mean = a / (a + b)
        score = 0.7 * mean + 0.3 * (fa / (fa + fb))
        if events[eid]:
            scored += 1
        out.append(f"[entries.{eid}]\nalpha = {a:.2f}\nbeta = {b:.2f}\nmean = {mean:.3f}\nscore = {score:.3f}\nevents = {events[eid]}\n")
    open(os.path.join(ROOT, "pool", "beliefs.toml"), "w").write("\n".join(out))
    # Tier B construction queue by the published rule
    queue = []
    for e in pool:
        if e["tier"] != "B":
            continue
        ch = cheapness(e["sweep_mode"])
        bonus = 0.5 if e.get("sectors") and e["sectors"] != ["open"] else 0.0
        queue.append({"id": e["id"], "priority": LEAP[e["difficulty"]] * ch + bonus,
                      "leap": LEAP[e["difficulty"]], "cheapness": ch, "sector_bonus": bonus,
                      "difficulty": e["difficulty"], "swept": events[e["id"]] > 0})
    queue.sort(key=lambda r: (-r["priority"], r["id"]))
    json.dump(queue, open(os.path.join(ROOT, "pool", "queue-ec1.json"), "w"), indent=1)
    print(f"pool entries: {len(pool)}; scored so far: {scored}")
    print("Tier B queue (top 30):")
    for i, r in enumerate(queue[:30], 1):
        print(f"  {i:2d}. {r['id']:8s} prio {r['priority']:.1f} (leap {r['leap']} x cheap {r['cheapness']} + {r['sector_bonus']}) {r['difficulty']}{'  [swept]' if r['swept'] else ''}")

if __name__ == "__main__":
    main()

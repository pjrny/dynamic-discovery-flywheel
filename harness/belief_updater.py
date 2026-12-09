#!/usr/bin/env python3
"""Week-1 stand-in for the organizer's Belief Updater (phase2-design §5.2).
NOT the Rust organizer — a transparent replay script so any AI/human can
regenerate state/beliefs.toml from the append-only logs and check the math.

Rule (phase2-design §2.3, addendum §3.1): per path Beta(a,b); a gate result
with score q and weight w updates a += w*q, b += w*(1-q). Problem fertility
F updates at lambda*w*q / lambda*w*(1-q), lambda = 0.3.
Decision score = 0.7 * path mean + 0.3 * fertility mean.
Priors are the Phase 2 §2.2 seed values hard-coded below (they are the
pre-registered starting point, also recorded in git history at B0).
"""
import json, glob, os

PRIORS = {  # path: (alpha, beta) — phase2-design §2.2
 "K1-P1": (3, 7), "K1-P2": (2.5, 7.5), "K1-P3": (1.5, 8.5), "K1-P4": (3.5, 6.5), "K1-P5": (1, 9),
 "K2-P1": (3, 7), "K2-P2": (2, 8), "K2-P3": (5.5, 4.5), "K2-P4": (3.5, 6.5), "K2-P5": (1, 9),
 "K3-P1": (5, 5), "K3-P2": (3, 7), "K3-P3": (2, 8), "K3-P4": (3.5, 6.5), "K3-P5": (2.5, 7.5),
 "K4-P1": (4, 6), "K4-P2": (2.5, 7.5), "K4-P3": (2, 8), "K4-P4": (3.5, 6.5), "K4-P5": (1, 9),
 "K5-P1": (4.5, 5.5), "K5-P2": (4, 6), "K5-P3": (3.5, 6.5), "K5-P4": (3, 7), "K5-P5": (1, 9),
}
FERT0 = {"K1": (2.3, 7.7), "K2": (3.0, 7.0), "K3": (3.2, 6.8), "K4": (2.6, 7.4), "K5": (3.2, 6.8)}
LAM = 0.3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    post = dict(PRIORS); fert = dict(FERT0); status = {}
    for path, (a0, b0) in PRIORS.items():
        status[path] = "seeded"
    for rf in sorted(glob.glob(os.path.join(ROOT, "problems", "*", "paths", "*", "results.jsonl"))):
        pid = rf.split(os.sep)[-4].split("-")[0] + "-" + rf.split(os.sep)[-2]
        for line in open(rf):
            if not line.strip(): continue
            e = json.loads(line); q, w = e["q"], e["w"]
            a, b = post[pid]; post[pid] = (a + w * q, b + w * (1 - q))
            pk = pid.split("-")[0]
            fa, fb = fert[pk]; fert[pk] = (fa + LAM * w * q, fb + LAM * w * (1 - q))
            status[pid] = f"G0 run ({e['batch']})"
    out = ["# beliefs.toml — GENERATED VIEW by harness/belief_updater.py from the append-only logs.",
           "# Never hand-edit. Priors: phase2-design §2.2. lambda = 0.3 [PARAM].",
           "# Thresholds (addendum §3.1): kill < 0.05, park 0.05-0.25, signal-probe >= 0.30,",
           "# promote >= 0.45 or CONFIRMED PEAKING at any score.", ""]
    for pk, (fa, fb) in fert.items():
        out.append(f"[fertility.{pk}]\nalpha = {fa:.2f}\nbeta = {fb:.2f}\nmean = {fa/(fa+fb):.3f}\n")
    for pid, (a, b) in post.items():
        pk = pid.split("-")[0]; fa, fb = fert[pk]
        mean = a / (a + b); score = 0.7 * mean + 0.3 * (fa / (fa + fb))
        out.append(f"[paths.{pid}]\nalpha = {a:.2f}\nbeta = {b:.2f}\nmean = {mean:.3f}\nscore = {score:.3f}\nstatus = \"{status[pid]}\"\n")
    open(os.path.join(ROOT, "state", "beliefs.toml"), "w").write("\n".join(out))
    for pid, (a, b) in post.items():
        pk = pid.split("-")[0]; fa, fb = fert[pk]
        print(pid, "mean", round(a/(a+b), 3), "score", round(0.7*a/(a+b) + 0.3*fa/(fa+fb), 3), status[pid])

if __name__ == "__main__":
    main()

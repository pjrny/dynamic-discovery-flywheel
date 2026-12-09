# NB-4 — K4 paging incumbents transcribed into a typed DSL (Step 1 only)

**Batch:** NB-4 (GE-DSL pilot, Step 1: transcription only). **Cost:** S, $0.
**Code:** `harness/nb4_k4_dsl.py` (deterministic, no RNG, ~20 s).
**Data:** `artifacts/datasets/nb4-k4-dsl-results.json`.
**Protocol:** exact DP optimum as control; exhaustive (pages=3, k=2)
len ≤ 7 (3,279 sequences, K4-P3) and exhaustive (pages=4, k=3) len ≤ 7
(21,844 sequences); cycle ratios at L=14 (3,2), L=16/24 (4,3) per
K4-P1 G1. **MAP-Elites evolution over the DSL (Step 2) was NOT run —
it is a separate, unapproved decision.**

**The Dueñez Contribution-1 test: does transcription alone buy
anything? Answer: no.** No online-feasible re-parameterisation
improves any incumbent's worst-case ratio; the single negative delta
in the table is a relabelling of an existing incumbent, verified
per-sequence. Reading: **FLAT**. q = 0.5, w = 2 (G0, deliverable
landed). No PEAKING signal anywhere (worst ratios are ~1.0–2.33,
nowhere near a 10⁻³ signal); the freeze rule was not triggered.

## 1. Controls (all PASS — scored only after they passed)

| Control | Check | Result |
|---|---|---|
| C1 | DSL transcription == original `k4_eval.py` implementations, per-sequence cost equality, all 3,279 (3,2) len ≤ 7 sequences | 0 mismatches; worst ratios reproduce K4-P3 exactly: LRU 1.5, FIFO 1.5, LIFO 2.3333, FWF 1.5 |
| C2 | Belady (lookahead = ∞) == DP optimum; DP optimum ≤ every algorithm's cost | 0 mismatches on all 3,279 sequences; 0 lower-bound violations |
| C3 | DSL worst ratios on exhaustive (4,3) len ≤ 7; LRU cross-checked against the original implementation directly | LRU/FIFO/FWF 1.5, LIFO 1.75; original LRU 1.5 — match |
| C4 | Lookahead h = 0 reproduces the baseline exactly (online leg) | 0 mismatches on 500 sequences × 4 incumbents |

Two bugs were caught **by** the controls before any number was
reported (both fixed in the committed script, full re-run after each
fix):

1. **Lookahead h = ∞ degenerated to LRU.** The first implementation
   treated "next use beyond horizon h" as the candidate set, so at
   h = ∞ no page qualified and the policy fell back to its key —
   C2 failed with 1,038 Belady-vs-DP mismatches. Fixed semantics:
   victim = furthest next use within the horizon, pages beyond the
   horizon count as infinitely far, ties broken by the policy's own
   key. C2 then passes 0/3,279.
2. **The LIFO alternation transcription was wrong.** A bare two-page
   alternation gives ratio **1.0** (both pages fit in the cache) —
   the negative control in the final run. The G1 pathology needs the
   resident prefix: load k pages, then alternate one fresh page
   against the most-recently-loaded page while the other k−1 pages
   sit resident. The corrected `resident_alternation` generator
   reproduces G1 exactly: (3,2) L=28 → 9.3333, and its canonical
   form is marginally *stronger* than G1's evolved winner on (4,3):
   7.75 vs 7.0, because G1's prefix contained a wasted hit (the
   repeated 0). Transcription canonicalised the adversary.

## 2. The parameter map — incumbents as typed DSL records

A policy is a record of eight typed fields:

```
Policy(key, direction, tiebreak, hit_update, fill, evict_mode,
       marking, lookahead)
```

| Field | Values | LRU | FIFO | LIFO | FWF |
|---|---|---|---|---|---|
| `key` | last_used / load_time / load_order / freq | last_used | load_time | load_time | load_time (inert) |
| `direction` | min / max over the key | min | min | max | min (inert) |
| `tiebreak` | lowest_page / highest_page / earliest_load / latest_load | earliest_load | earliest_load | latest_load | earliest_load (inert) |
| `hit_update` | refresh / none | refresh | none | none | none |
| `fill` | append / victim_slot | append | append | append | append |
| `evict_mode` | single / flush_all | single | single | single | **flush_all** |
| `marking` | off / mark | off | off | off | off |
| `lookahead` | 0 online / h>0 bounded foresight / −1 Belady | 0 | 0 | 0 | 0 |

### Hidden parameters the transcription exposed

- **Tie-breaking — inert for all four incumbents.** Every key the
  DSL exposes is injective over the cache (distinct load/request
  times), so no tie can arise on this protocol. All nine tie-break
  variants score delta exactly 0.0 (see §3). The parameter only
  becomes live under a colliding key: with `key=freq`, tie-break
  moves the worst ratio (2.0 with earliest_load vs 2.3333 with the
  other three) — proof the parameter is real, just unidentifiable
  from the incumbents alone.
- **Hit-update — the single bit separating LRU from FIFO.**
  `key=last_used` + `hit_update=none` collapses exactly to
  `key=load_time`: the (key, hit_update) pairs are redundant, and
  the flip variants score delta 0.0 in both directions (LRU→FIFO
  and FIFO→LRU are the same algorithm under two spellings).
- **Fill position — invisible in the original code** (always append
  after remove). It only affects list-order eviction (FIFO/LIFO);
  key-based eviction (LRU) is unaffected. All three fill variants
  score delta 0.0.
- **Evict-mode — FWF's flush-all is a mode, not a key.** The whole
  key/tiebreak machinery is inert under `flush_all`. Flipping FWF
  to single-eviction with `key=last_used` reproduces LRU exactly
  (delta 0.0) — FWF differs from LRU only in the flush.
- **Marking — a latent axis no incumbent uses.** Evict-unmarked-by-
  key (the MARK family) lives inside the same DSL. It does not help
  here: marking variants worsen the (3,2) finite-horizon worst
  ratio to 2.0 (delta +0.5), (4,3) unchanged at 1.5.
- **Lookahead — the online/offline boundary as a parameter.**
  h = 0 is online; h > 0 is bounded foresight; h = −1 is Belady,
  verified equal to the DP optimum (C2). See §3 reference rows.
- **Initial cache — a protocol constant, not a policy parameter.**
  Empty start (first k faults free) is shared by all four.
- **Adversary side (G1 survivors transcribed as instance
  generators).** Stuttered cycle: pure (k+1)-cycle + s immediate
  repeats, s ∈ {0..5} observed — the stutter count is the
  adversary's hidden parameter. Resident-alternation: load k pages,
  then alternate one fresh page against the most-recently-loaded
  page — the resident prefix is load-bearing (see §1, correction 2).

## 3. Re-parameterisation delta table

One-factor-at-a-time from each incumbent baseline, exhaustive
worst ratios. Δ = variant worst − incumbent worst (negative = the
variant is better on that exhaustive set). Baselines: (3,2)
LRU/FIFO/FWF 1.5, LIFO 2.3333; (4,3) LRU/FIFO/FWF 1.5, LIFO 1.75.
Cycle ratios are the pure-cycle ratios at L=14 (3,2) / L=16, L=24
(4,3) — unchanged for every online variant except the direction
flips (see notes).

### 3a. Tie-break, hit-update, key, fill — all delta 0.0 (15 variants)

| Variant | Worst (3,2) | Worst (4,3) | Δ(3,2) | Δ(4,3) |
|---|---|---|---|---|
| LRU/FIFO/LIFO tiebreak ∈ {lowest_page, highest_page, latest_load} (9 variants) | = incumbent | = incumbent | 0.0 | 0.0 |
| LRU hit_update=none; FIFO hit_update=refresh | 1.5 | 1.5 | 0.0 | 0.0 |
| LRU key=load_time; FIFO key=last_used; LIFO key=last_used | = incumbent | = incumbent | 0.0 | 0.0 |
| FIFO/LIFO/LRU fill=victim_slot (3 variants) | = incumbent | = incumbent | 0.0 | 0.0 |
| FWF evict_mode=single, key=last_used (= LRU) | 1.5 | 1.5 | 0.0 | 0.0 |

### 3b. Direction flips, marking, frequency key — worse, never better

| Variant | Worst (3,2) | Worst (4,3) | Δ(3,2) | Δ(4,3) |
|---|---|---|---|---|
| LRU direction=max (MRU) | 2.3333 | 1.75 | +0.8333 | +0.25 |
| FIFO direction=max (= LIFO shape) | 2.3333 | 1.75 | +0.8333 | +0.25 |
| **LIFO direction=min** | **1.5** | **1.5** | **−0.8333** | **−0.25** |
| LRU marking=mark | 2.0 | 1.5 | +0.5 | 0.0 |
| FIFO marking=mark | 2.0 | 1.5 | +0.5 | 0.0 |
| FWF marking=mark + single | 2.0 | 1.5 | +0.5 | 0.0 |
| LFU (freq,min) tiebreak=lowest/highest/latest_load | 2.3333 | 1.75 | +0.8333 | +0.25 |
| LFU (freq,min) tiebreak=earliest_load | 2.0 | 1.5 | +0.5 | 0.0 |
| MFU (freq,max) tiebreak=lowest_page | 2.3333 | 1.75 | +0.8333 | +0.25 |

**The LIFO direction=min "improvement" is a relabelling, not a
win.** Per-sequence cost equality on all 3,279 (3,2) sequences shows
LIFO-with-direction=min is exactly FIFO (evict earliest-loaded =
FIFO by definition). The script checks this mechanically for every
negative-delta variant: genuine improvers = []. No new algorithm
emerges from re-parameterisation; the direction flip just walks
between two incumbents that already exist.

Side notes: MRU (LRU direction=max) is *optimal* on pure cycles
(ratio 1.0 at all three cycle lengths) but worst-case 2.3333
elsewhere — the cycle ratio and the exhaustive worst ratio measure
different things, and the DSL keeps them separate. The marking
worsening (2.0 on (3,2)) is a finite-horizon effect: marking is
still k-competitive asymptotically; it just pays more inside len ≤ 7.

### 3c. Lookahead reference rows — OFFLINE class, not candidates

| Variant | Worst (3,2) | Worst (4,3) | Δ(3,2) |
|---|---|---|---|
| LRU lookahead h=1 | 1.3333 | 1.25 | −0.1667 |
| LRU lookahead h=2 | 1.3333 | 1.25 | −0.1667 |
| LRU lookahead h=3 | 1.3333 | 1.0 | −0.1667 |
| Belady (h=∞) | 1.0 | 1.0 | −0.5 |

One request of foresight buys the whole available improvement on
(3,2) (1.5 → 1.3333) and then saturates — h=2 and h=3 add nothing
there; on (4,3), h=3 reaches the optimum (1.0). These rows bound
the parameter space: they show what the DSL's lookahead axis is
worth *when future information is allowed*, which is exactly why
they are excluded from the "does transcription buy anything"
verdict — they are not online algorithms, and no online variant
reaches them.

## 4. Adversary side — stuttered cycles at matched length

G1's matched-length control, re-derived from the DSL instance
generator (stuttered cycles with s repeats spread evenly, total
length fixed):

| Instance | s=0 | s=1 | s=2 | s=3 | s=5 | Pure cycle, same length |
|---|---|---|---|---|---|---|
| (3,2) L=26, LRU/FIFO/FWF | 1.8571 | 1.7857 | 1.8462 | 1.7692 | 1.75 | 1.8571 |
| (4,3) L=30, LRU/FIFO/FWF | 2.5 | 2.4167 | 2.3333 | 2.4545 | 2.2727 | 2.5 |

Stuttering never beats the pure cycle at matched length (P5 holds
on both instance classes). The s=2 row on (3,2) reproduces G1's
evolved 1.8462 exactly — the evolved winners were stuttered cycles
with 2 repeats, and the DSL generator now produces them directly.

## 5. Pre-registered predictions — scored (Governance V2 §2)

Declared in `harness/nb4_k4_dsl.py` before execution; information
set: K4-P3 survivors table, K4-P1 G1 ratio tables, the original
`k4_eval.py` code.

| # | Prediction | Outcome |
|---|---|---|
| P1 | Controls pass (DSL reproduces originals exactly) | **True** — C1–C4 all pass, 0 mismatches |
| P2 | Tie-breaking inert for all incumbents (all Δ 0.0) | **True** — 9/9 variants Δ 0.0 on both classes |
| P3 | No online re-parameterisation improves the (3,2) worst ratio or repairs LIFO | **True, as refined** — the one negative delta (LIFO direction=min) is verified per-sequence identical to FIFO; genuine improvers = [] |
| P4 | Lookahead h≥1 improves ratios toward Belady == OPT | **True** — h=1 → 1.3333, saturates on (3,2); Belady == DP (C2) |
| P5 | Stuttered cycles never beat the pure cycle at matched length | **True** — both classes, all s |

## 6. Verdict — the Dueñez Contribution-1 test

Transcription delivered a precise parameter map (eight typed
fields; six hidden parameters named, two of them — tie-break and
fill — proven inert, one — marking — proven live but harmful, one
— lookahead — proven to be the online/offline boundary) and a
complete delta table. **But transcription alone buys nothing on
the score that matters:** every online-feasible re-parameterisation
is either identical to an incumbent (Δ 0.0, including all
tie-break, hit-update, key, and fill variants), a relabelling of
another incumbent (LIFO direction=min ≡ FIFO), or strictly worse
(direction flips, marking, LFU/MFU). The only axis that improves
worst-case ratios is lookahead, which changes the algorithm class
(online → offline), not the parameterisation. This matches the
audit's correction of the Dueñez figures: the paper's 17.1×–41.0×
were the pre-search damping re-parameterisation at higher error —
here, the analogous re-parameterisation step yields exactly zero,
and the honest report is that the incumbents already sit at the
exhaustive optimum of their own parameter neighbourhood on this
protocol.

**What this licenses:** Step 2 (MAP-Elites evolution over the DSL)
is a separate decision and is **not** licensed by this result — the
result actually weakens its prior slightly, since the DSL's
neighbourhood contains no better online point for evolution to
find by re-parameterisation alone; any Step 2 case would have to
rest on new key families or a changed instance class, not on the
transcription. The DSL itself is reusable infrastructure: any
future K4 candidate enters through the same typed record and the
same exhaustive protocol, and the lookahead axis gives the
programme a calibrated online/offline boundary for K4.

## 7. Corrections and notes for the ledger

- **Correction (script bug, caught by control C2):** first
  lookahead implementation degenerated Belady to LRU at h = ∞
  (1,038 mismatches); fixed semantics, full re-run, C2 passes.
- **Correction (transcription error, caught by the negative
  control):** bare two-page alternation is not the LIFO pathology
  (ratio 1.0); the resident prefix is load-bearing. Corrected
  generator reproduces G1's 9.3333 exactly and canonicalises the
  (4,3) winner to 7.75 (vs G1's evolved 7.0 — the evolved prefix
  wasted one hit).
- **(4,3) baseline note:** LIFO's exhaustive len ≤ 7 worst is 1.75
  (not 2.3333 — that is the (3,2) figure); the argmax sequence is
  `0,1,2,3,2,3,2`, i.e. the resident-alternation shape already at
  len 7.
- No non-FLAT reading. No blocker. No evolution/search/optimisation
  run. $0 external spend.

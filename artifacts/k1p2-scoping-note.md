# K1-P2 — candidate weakest open special cases (B3, 2026-12-08)

**Status: UNVETTED candidate list.** K1-P2's design requires a human
literature filter before any entry is treated as genuinely open
(M4 discount: the Erdos-#333 rediscovery failure mode). No human has
filtered this list yet.

1. **Small-rank cases.** For matrices of rank <= 3 the log-rank bound is
   within reach of exhaustive/structural analysis; extend K1-P1's exact
   harness to rank-structured families and look for where D(f) first
   separates from log rank by a growing factor.
2. **The square-root frontier.** The best general upper bound is
   D(f) = O(sqrt(rank) log rank)-shaped (Lovett). Any explicit family
   with D(f) >= (log rank)^{2+eps} at growing rank is a refutation
   candidate; any proof technique that beats sqrt on a named class is a
   step. (Phase 1 noted an unreviewed claim of breaking the sqrt
   barrier — UNVERIFIED; the filter must check it first.)
3. **Structured classes:** monotone Boolean functions, XOR functions
   (rank over GF(2) vs over R diverge — the harness must record the
   field, cf. the K5 characteristic lesson), and functions whose
   matrices are 0/1 with bounded VC-dimension.

Reading: scoping deliverable landed in provisional form. B4: NO-SIGNAL-YET.

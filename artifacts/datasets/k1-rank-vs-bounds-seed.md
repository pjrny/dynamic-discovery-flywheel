# K1-P1 seed dataset — rank vs cheap bounds, small Boolean functions

Provenance: computed exactly in B1 (2026-12-08) with sympy rational rank;
fooling-set sizes exact for n<=2, greedy lower bound for n=3.
Columns: exact rank of the communication matrix, log2(rank) (the log-rank
quantity), log2(#distinct rows) and fooling-set size (both <= D(f)).

What it is: the seed of the K1-P1 finite frontier — 6 standard functions
(EQ, IP, GT, DISJ, AND, OR) at n = 1..3. All values agree with the classical
closed forms where those exist (rank(EQ_n) = 2^n; rank(IP_n) = rank(GT_n) =
2^n - 1; rank(AND_n) = 1). No spike analysis has been run yet — at n<=3
nothing here is extremal; the dataset exists so K1-P3 and later mining have
a verified baseline. Reading: NO-SIGNAL-YET (see B4 compilation).

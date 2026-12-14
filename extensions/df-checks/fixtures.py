"""Frozen engineering examples. No historical material, outcomes or benchmark identifiers."""
from random import Random
from itertools import combinations
KINDS=('orders','rectangle','greedy','censor')
def suite():
    rng=Random(67204519)
    seen=set()
    for i in range(25):
        for op in KINDS:
            for _ in range(500):
                if op=='orders':
                    n=rng.randint(4,8)
                    seq=rng.sample(range(n),n)
                    edges=[[u,v] for u,v in combinations(seq,2) if rng.randrange(4)==0]
                    args=dict(n=n,edges=edges)
                elif op=='rectangle':
                    args=dict(a=rng.randint(2,20),b=rng.randint(2,20),k=rng.randint(2,30))
                elif op=='greedy':
                    lo=rng.randint(2,7)
                    args=dict(seed=[lo,lo+rng.randint(1,8)],cap=rng.randint(21,90),terms=rng.randint(4,17))
                else:
                    trials=rng.randint(3,12);cells=[]
                    for j in range(1,rng.randint(3,6)):
                        yes=rng.randint(0,trials)
                        no=rng.randint(0,trials-yes)
                        if i%3==0 and j==2:yes=no=0
                        cells.append([j,7,yes,no,trials-yes-no])
                    args=dict(trials=trials,cells=cells)
                if repr(args) not in seen:
                    seen.add(repr(args))
                    yield op,args
                    break
            else:raise RuntimeError('duplicate')

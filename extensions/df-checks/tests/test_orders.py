import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import orders as m
from copy import deepcopy

def need(value):
    if not value:raise AssertionError
args={'n':4,'edges':[[2,3],[3,1],[2,0]]}
r=m.propose(args)
# The maximal sets of the ideals have labels {},0,1,2,3,01,03.
need(r=={'pairs':[[0,0],[1,5],[2,14],[3,15],[4,4],[8,12],[9,13]],'counts':[1,4,2,0,0]})
need(m.check(args,r))
reverse=dict(args,edges=[[v,u] for u,v in args['edges']])
need(m.propose(reverse)['counts']==r['counts'] and not m.check(reverse,r))
need(m.propose(dict(args,edges=args['edges']+[[2,1]]))==r)
for n in (1,2,7,11,12):
    for edges in ([],[[i+1,i] for i in range(n-1)]):
        a=dict(n=n,edges=edges)
        v=m.propose(a)
        need(m.check(a,v) and len(v['pairs'])==(n+1 if edges else 2**n))
for bad in [None,[],dict(args,n=True),dict(args,n=13),dict(args,n=0),dict(args,q=1),
            *[dict(args,edges=e) for e in ([[0,1],[1,0]],[[1,1]],[[1,-1]],[[2,3],[2,3]],[[True,2]],[[0,4]])]]:
    need(not m.check(bad,r))
    try:m.propose(bad)
    except ValueError:continue
    raise AssertionError
for field,value in [('pairs',r['pairs'][1:]),('pairs',r['pairs'][::-1]),('pairs',[[False,0]]+r['pairs'][1:]),
                    ('counts',[True,4,2,0,0]),('counts',[1,4,1,0,0]),('source','extra')]:
    need(not m.check(args,dict(r,**{field:value})))
for j in range(len(r['pairs'])):
    v=deepcopy(r);v['pairs'][j][1]^=1
    need(not m.check(args,v))
dup=deepcopy(r);dup['pairs'][2]=dup['pairs'][1]
need(not m.check(args,dup))
print('PASS orders: 10 boundary examples, 12 invalid domains, 14 receipt corruptions and direction checks')

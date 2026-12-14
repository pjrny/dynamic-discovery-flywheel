"""All antichains, not just maximal ones. Input is a finite directed acyclic graph."""
def _data(args):
    if type(args) is not dict or set(args)!={'n','edges'}:raise ValueError('arguments')
    n=args['n']; edges=args['edges']
    if type(n) is not int or not 1<=n<=12 or type(edges) is not list or len(edges)>n*(n-1)//2:
        raise ValueError('bounds')
    if any(type(e) is not list or len(e)!=2 or any(type(x) is not int or not 0<=x<n for x in e)
           or e[0]==e[1] for e in edges) or len({tuple(e) for e in edges})!=len(edges):
        raise ValueError('edge')
    return n,edges

def propose(args):
    n,edges=_data(args)
    # Each vertex starts with its direct strict predecessors. Close under reachability.
    lower=[0]*n
    for i,j in edges: lower[j]|=1<<i
    for via in range(n):
        for j in range(n):
            if lower[j]>>via&1:lower[j]|=lower[via]
    if any(r>>i&1 for i,r in enumerate(lower)):raise ValueError('cycle')
    comparable=[r|(1<<i) for i,r in enumerate(lower)]
    for j in range(n):
        for i in range(n):
            if lower[j]>>i&1:comparable[i]|=1<<j
    pairs=[]
    def generate(opened,selected,ideal):
        if not opened:
            pairs.append([selected,ideal])
            return
        bit=opened&-opened
        i=bit.bit_length()-1
        generate(opened^bit,selected,ideal)
        generate(opened&~comparable[i],selected|bit,ideal|bit|lower[i])
    generate((1<<n)-1,0,0)
    hist=[0]*(n+1)
    for ant,_ in pairs:hist[ant.bit_count()]+=1
    return dict(pairs=sorted(pairs),counts=hist)

def check(args,result):
    try:n,edges=_data(args)
    except ValueError:return False
    if type(result) is not dict or result.keys()!={'pairs','counts'}:return False
    pairs=result['pairs']; hist=result['counts']
    if type(pairs) is not list or not 1<=len(pairs)<=1<<n or type(hist) is not list or len(hist)!=n+1:return False
    if any(type(h) is not int or h<0 for h in hist):return False
    if any(type(t) is not list or len(t)!=2 or any(type(k) is not int or not 0<=k<1<<n for k in t) for t in pairs):return False
    # Independent order check by successively removing minimal vertices.
    pending=set(range(n))
    while pending:
        incoming={j for i,j in edges if i in pending}
        sources=pending-incoming
        if not sources:return False
        pending.difference_update(sources)
    # Test downsets on the direct arrows only. Maxima are vertices without
    # outgoing arrows inside a downset. This deliberately does not use lower.
    seen={}; observed=[0]*(n+1)
    for ideal in range(1<<n):
        if any((ideal>>j)&1 and not (ideal>>i)&1 for i,j in edges):continue
        maximal=ideal
        for i,j in edges:
            if (ideal>>j)&1:maximal&=~(1<<i)
        if maximal in seen:return False
        seen[maximal]=ideal
        observed[maximal.bit_count()]+=1
    return hist==observed and pairs==[[m,seen[m]] for m in sorted(seen)]

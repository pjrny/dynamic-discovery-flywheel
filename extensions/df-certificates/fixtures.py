"""Generated software checks only. There is no study input adapter."""
from itertools import combinations
KINDS=('graph','profile')

def suite():
    return [('graph',dict(operation=1,dimension=6))]+[('profile',dict(operation=0,dimension=k)) for k in (1,2,3)]

def require(ok):
    if not ok:raise ValueError('fixture invariant')

def graph_summary(result):
    require(type(result) is dict and set(result)=={'vertices','matching_le_two','degree_le_two'} and
        type(result['vertices']) is int and result['vertices']==6)
    a,b=result['matching_le_two'],result['degree_le_two']
    require(all(type(s) is str and len(s)==8192 and all(k in '0123456789abcdef' for k in s) for s in (a,b)))
    matching=int(a,16)
    degree=int(b,16)
    edges=list(combinations(range(6),2))
    def bit(pairs):return sum(1<<edges.index(tuple(sorted(e))) for e in pairs)
    cycle=bit([(k,(k+1)%6) for k in range(6)])
    triangles=bit([(0,1),(1,2),(0,2),(3,4),(4,5),(3,5)])
    star=bit([(0,1),(0,2),(0,3)])
    disjoint=bit([(0,1),(2,3),(4,5)])
    skip=bit([(0,1),(0,2),(1,3),(4,5)])
    for mask,m,d in ((cycle,0,1),(triangles,1,1),(star,1,0),(disjoint,0,1),(skip,0,1),(0,1,1),(32767,0,0)):
        require(((matching>>mask)&1,(degree>>mask)&1)==(m,d))
    # A degree-two graph with six edges is 2-regular. On six vertices it
    # is one cycle or two triangles. The latter are exactly the balanced cuts.
    triangles_expected=set()
    for a,b in combinations(range(1,6),2):
        left={0,a,b}
        triangles_expected.add(bit([(x,y) for x,y in edges if (x in left)==(y in left)]))
    eligible=degree&matching
    allowed_by_edges=[0]*16
    mask_winners=[]
    degree_only=[]
    differences=[0]*16
    for mask in range(32768):
        if (degree>>mask)&1:
            e=mask.bit_count()
            require(e<=6)
            if e==6:degree_only.append(mask)
            if (eligible>>mask)&1:
                allowed_by_edges[e]+=1
                if e==6:mask_winners.append(mask)
            else:differences[e]+=1
    require(len(degree_only)==70 and set(mask_winners)==triangles_expected and len(mask_winners)==10)
    return dict(graph_masks=32768,predicate_bits=65536,matching_le_two=matching.bit_count(),degree_le_two=degree.bit_count(),
        both=eligible.bit_count(),changed_without_degree_gate=32768-matching.bit_count(),
        changed_with_degree_gate=sum(differences),degree_six_edge_count=len(degree_only),
        six_edge_eligible=mask_winners,changed_six_edge=len(degree_only)-len(mask_winners),
        eligible_by_edges=allowed_by_edges,changed_by_edges=differences,anchors=7)

def inspect_profile(n,value):
    require(type(n) is int and n in (1,2,3))
    size=1<<n
    require(type(value) is dict and set(value)=={'dimension','denominator','rows','tail_peak','maximizers'} and
        type(value['dimension']) is int and value['dimension']==n and type(value['denominator']) is int and
        value['denominator']==size**2 and type(value['tail_peak']) is int and type(value['rows']) is list
        and len(value['rows'])=={1:3,2:6,3:20}[n])
    ids=[];tails={}
    for row in value['rows']:
        require(type(row) is dict and set(row)=={'table','mass','coefficients'})
        t=row['table'];c=row['coefficients'];m=row['mass']
        require(type(t) is str and type(c) is list and type(m) is list and len(c)==size and len(m)==n+1 and
            all(type(k) is int for k in c+m))
        word=int(t,16)
        require(0<=word<(1<<size) and format(word,f'0{(size+3)//4}x')==t and (not ids or word>ids[-1]))
        ids.append(word)
        # Independently invert every retained vector by repeated adjacent differences.
        v=c.copy()
        stride=1
        while stride<size:
            for start in range(0,size,2*stride):
                for j in range(start,start+stride):
                    v[j],v[j+stride]=v[j]+v[j+stride],v[j]-v[j+stride]
            stride*=2
        require(v==[size*(1-2*((word>>k)&1)) for k in range(size)])
        edges=[0]*n
        for x in range(size):
            for i in range(n):
                if not x>>i&1:
                    y=x|(1<<i)
                    u,w=(word>>x)&1,(word>>y)&1
                    require(u<=w)
                    edges[i]+=w-u
        require(c[0]==size-2*word.bit_count() and [c[1<<i] for i in range(n)]==[2*d for d in edges])
        require(sum(m)==size**2 and sum(k*v for k,v in enumerate(m))==2*size*sum(edges))
        require(all(m[k]==sum(x*x for i,x in enumerate(c) if i.bit_count()==k) for k in range(n+1)))
        tails[t]=sum(m[2:])
    top=max(tails.values())
    require(value['tail_peak']==top and value['maximizers']==[t for t,num in tails.items() if num==top])
    return len(ids)

def controls(task,value):
    if task==suite()[0][1]:return bool(graph_summary(value))
    require(task in [t for k,t in suite() if k=='profile'])
    return bool(inspect_profile(task['dimension'],value))

def crosscheck(results):
    from faults import check
    require(len(results)==4)
    rows=sum(inspect_profile(n,results[n]) for n in (1,2,3))
    require(rows==29)
    faults=check(results)
    require(faults['profile_rejected']>=10 and faults['graph_rejected']>=3)
    return dict(graph=graph_summary(results[0]),profile_rows=rows,retained_coefficients=3*2+6*4+20*8,
        independent_inverse=True,edge_identities=True,mutations=faults)

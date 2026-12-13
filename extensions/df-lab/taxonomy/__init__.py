"""Versioned coordinates and a small public structural vocabulary."""
from hashlib import sha256
import json, re

def require(condition, why):
    if not condition:
        raise ValueError(why)

def pin(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',',':'),
                             ensure_ascii=False, allow_nan=False).encode('utf-8')).hexdigest()

def valid(digest):
    return type(digest) is str and re.fullmatch('[0-9a-f]{64}',digest) is not None and len(set(digest))>1

def identity(namespace, version, digest):
    require(all(type(x) is str and re.fullmatch('[A-Za-z0-9][A-Za-z0-9._/-]{0,95}',x)
                for x in (namespace,version)) and valid(digest), 'unknown version')
    return pin([namespace,version,digest])

def extension(parent, namespace, version, axes, crosswalk):
    require(valid(parent) and valid(crosswalk), 'missing parent or crosswalk')
    require(type(axes) is dict and 0 < len(axes) <= 64 and
            all(valid(k) and valid(v) for k,v in axes.items()), 'axis definitions')
    return identity(namespace,version,pin([parent,axes,crosswalk]))

RELATIONS={'exact','broader','narrower','overlap','conflict','unknown'}

def map_status(row, source, target, scope, rule, registry):
    """Human-side triage only. Registry is a locally trusted set of reviewed row digests."""
    require(type(registry) in (set,frozenset) and all(valid(x) for x in registry),'review set')
    require(type(row) is dict and row.keys()=={'source','target','scope','rule','class','evidence',
            'reviewers','confidence','calibration'}, 'mapping shape')
    require(all(valid(k) for k in (source,target,scope,rule)) and source!=target, 'unknown identity')
    require([row[k] for k in ('source','target','scope','rule')]==[source,target,scope,rule], 'direction or version')
    require(row['class'] in RELATIONS, 'mapping class')
    confidence=row['confidence']
    require((confidence is None and row['calibration'] is None) or
            (type(confidence) in (int,float) and 0<=confidence<=1 and valid(row['calibration'])), 'uncalibrated')
    ids=row['reviewers']
    require(type(ids) is list and all(valid(x) for x in ids) and len(set(ids))==len(ids),'review IDs')
    if row['class']=='exact' and valid(row['evidence']) and len(ids)>=2 and pin(row) in registry:
        return 'reviewed_for_this_direction'
    return 'unmapped'

def blind(edges, allowed, random_bytes):
    """One-shot projection. Keep the returned private legend outside the worker."""
    require(type(edges) is list and 0<len(edges)<=128 and type(allowed) is set and
            2<=len(allowed)<=64 and all(valid(x) for x in allowed),'coordinates')
    require(all(type(e) is list and len(e)==3 and e[0] in allowed and e[2] in allowed
            and e[0]!=e[2] and type(e[1]) is int and e[1] in (1,2,3) for e in edges),'relation')
    require(len(set(map(tuple,edges)))==len(edges) and {e[i] for e in edges for i in (0,2)}==allowed,'sparse graph')
    handles={k:random_bytes(16).hex() for k in sorted(allowed)}
    require(len(set(handles.values()))==len(handles) and all(len(x)==32 for x in handles.values()),'handle collision')
    packet={'edges':sorted([handles[a],b,handles[c]] for a,b,c in edges)}
    return packet, {v:k for k,v in handles.items()}

def role_graph(packet):
    """Translate the supported subgraph only. Never pass the private legend to a reviewer."""
    require(type(packet) is dict and set(packet)=={'edges'},'unexpected graph properties')
    edges=packet['edges']
    require(type(edges) is list and 1<=len(edges)<=16,'role edge limit')
    require(all(type(e) is list and len(e)==3 and type(e[1]) is int and e[1] in (1,2)
                and e[0]!=e[2] and all(type(h) is str and re.fullmatch('[a-f0-9]{32}',h)
                for h in (e[0],e[2])) for e in edges),'unsupported relation or handle')
    handles=sorted({h for a,r,b in edges for h in (a,b)})
    require(len(handles)<=8 and len({tuple(e) for e in edges})==len(edges),'role graph capacity')
    local={v:f'N{i}' for i,v in enumerate(handles,1)}
    return {'nodes':list(local.values()),'edges':sorted([local[a],f'R{r}',local[b]] for a,r,b in edges)}

def cover(intervals, lower, upper):
    """Require each index of [lower,upper) exactly once. A missing endpoint blocks completion."""
    require(type(lower) is int and type(upper) is int and 0<=lower<upper,'range')
    require(type(intervals) is list and 0<len(intervals)<=10000 and
            all(type(pair) is list and len(pair)==2 and all(type(v) is int for v in pair)
                for pair in intervals),'interval shape')
    cursor=lower
    for lo,hi in sorted(intervals):
        require(lo==cursor and lo<hi<=upper, 'gap, overlap or duplicate')
        cursor=hi
    require(cursor==upper,'incomplete')
    return True

"""Read exact, separately authorized integer triples. Never scan a bulk value store."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import closed


def strict_pairs(rows):
    out=dict(rows)
    closed.require(len(out)==len(rows),"duplicate fields")
    return out


def invalid(_):
    raise ValueError("non-integer value")


def local_file(path,root):
    closed.require(path.is_file() and not path.is_symlink() and
                   path.resolve(strict=True).parent==root and path.stat().st_nlink==1,"file must be local")


def load(root,key):
    path=root/(key+".json")
    local_file(path,root)
    maximum=4096 if key.startswith("slot-") else 16*1024*1024
    with path.open("rb") as f:
        body=f.read(maximum+1)
    closed.require(len(body)<=maximum,"oversize")
    return json.loads(body.decode("utf8"),object_pairs_hook=strict_pairs,parse_constant=invalid,parse_float=invalid)


def review(folder,trust_hash,seal,register_head,authority_file):
    closed.pins(trust_hash,seal,register_head)
    root=Path(folder).resolve(strict=True)
    target=Path(authority_file).absolute()
    parent=target.parent.resolve(strict=True)
    closed.require(root.is_dir() and not parent.is_relative_to(root),"separate authority required")
    def current():
        local_file(target,parent)
        with target.open("rb") as f:
            raw=f.read(66)
        closed.require(raw in (register_head.encode(),register_head.encode()+b"\n"),"revoked or stale")
        return register_head
    current()
    criteria=load(root,"trust")
    closed.require(closed.pin(criteria)==trust_hash,"untrusted criteria")
    def selective(i):
        closed.require(type(i) is int and 0<=i<closed.LIMIT,"unregistered slot")
        current()
        return load(root,"slot-%04d"%i)
    return closed.compare(load(root,"plan"),criteria,load(root,"manifests"),load(root,"anchor"),
        trusted_seal=seal,check_log=load(root,"checks"),trust_hash=trust_hash,
        grant=load(root,"grant"),meter_log=load(root,"meter"),head=register_head,
        read_head=current,read_case=selective)


if __name__=="__main__":
    try:
        report=review(*sys.argv[1:])
        print(json.dumps(report,sort_keys=True,allow_nan=False))
    except (ValueError,OSError,KeyError,AttributeError,IndexError,TypeError,OverflowError,RecursionError):
        print('{"status":"held"}')
        sys.exit(2)

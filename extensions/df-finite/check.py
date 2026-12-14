"""Check a self-contained finite witness locally, without starting any search."""
import hashlib, json, sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PIN={'spectrum': '4403365222ba06242faf217dfd2170fe2d859736c214d6387bda2b3169044cac', 'poset': '26e424ffb625f89b10e64079d37271b23685e2c3640c3107cb26bbeebbac6c32', 'tensor': '065701c80482d5a246a5803b209a4b1a2f4cea203defa7faa1dba0b068219ab2', 'large_order': '09c520a9c0a6bc6b475f21485259f70755ccb52b7257b61bb00132e3362504be'}
API='finite-check/1'
LIMIT=262144


def must(b):
    if not b:
        raise ValueError('invalid evidence')


def digest(b):
    return hashlib.sha256(b).hexdigest()


def encode(o):
    return json.dumps(o,sort_keys=True,allow_nan=False,separators=(',',':')).encode('ascii')


def unique(items):
    obj=dict(items)
    must(len(items)==len(obj))
    return obj


def decode(b):
    must(type(b) is bytes and 1<=len(b)<=LIMIT)
    obj=json.loads(b.decode('utf8'),object_pairs_hook=unique,parse_constant=lambda _:must(False))
    encode(obj)
    return obj


def module(name):
    must(type(name) is str and name in PIN)
    path=ROOT/name/(name+'.py')
    must(path.resolve()==path and digest(path.read_bytes())==PIN[name])
    spec=spec_from_file_location('math_checker',path)
    m=module_from_spec(spec)
    spec.loader.exec_module(m)
    m.solve=None
    return m


def verify(x):
    must(type(x) is dict and set(x)=={'schema','kernel','revision','payload','assignment','witness'})
    k=x['kernel']
    must(x['schema']==API and type(k) is str and k in PIN and x['revision']==PIN[k])
    must(digest(encode([API,k,PIN[k],x['payload']]))==x['assignment'])
    h=digest(encode(x))
    must(module(k).verify(x['payload'],x['witness']) is True and h==digest(encode(x)))
    return dict(status='checked',schema=API,kernel=k,revision=PIN[k],assignment=x['assignment'],
                evidence=h,admitted=False,scientific_q=None,research_authority=False)


def main(args):
    must(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode)
    if args==['check']:
        return verify(decode(sys.stdin.buffer.read(LIMIT+1)))
    if args==['list']:
        for name in PIN:
            module(name)
        return dict(schema=API,kernels=PIN)
    if args==['examples']:
        p=ROOT/'examples.jsonl'
        must(p.resolve()==p and p.stat().st_size<2**20)
        x=p.read_bytes()
        must(digest(x)=='6fae8364f8ee528be10bbbef33e270c219ce0894e22ab87d0468d4a111f8e5d7')
        replies=[verify(decode(row)) for row in x.splitlines()]
        must(len(replies)==len({r['assignment'] for r in replies})==34)
        return dict(checked=len(replies),source='generated',scientific_q=None,admitted=False)
    raise ValueError('command')


if __name__=='__main__':
    try:
        sys.stdout.buffer.write(encode(main(sys.argv[1:]))+b'\n')
    except Exception:
        print('{"admitted":false,"scientific_q":null,"status":"held"}')
        raise SystemExit(2)

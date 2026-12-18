"""Python 3.11+ interchange. Only the integer and printable ASCII profile is supported."""
import hashlib
import json
import sys

LIMIT = 2**53-1


def check(x):
    if x is None or type(x) is bool:
        return
    if type(x) is int and -LIMIT <= x <= LIMIT:
        return
    if type(x) is str and all(32 <= ord(c) <= 126 for c in x):
        return
    if type(x) is list:
        for item in x:
            check(item)
        return
    if type(x) is dict:
        for k, v in x.items():
            if type(k) is not str:
                raise ValueError("key")
            check(k)
            check(v)
        return
    raise ValueError("unsupported type")


def encode(x):
    check(x)
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def fingerprint(raw):
    if len(raw) > 65536 or encode(json.loads(raw)) != raw:
        raise ValueError("noncanonical or duplicate key")
    return hashlib.sha256(raw).hexdigest()


if __name__ == "__main__":
    try:
        print(fingerprint(sys.stdin.buffer.read(65538).rstrip(b"\r\n")))
    except (ValueError, RecursionError):
        sys.exit(2)

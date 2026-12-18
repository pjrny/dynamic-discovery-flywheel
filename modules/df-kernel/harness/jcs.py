"""Binary64 interchange, with strict canonical parsing for already signed records."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

_spec = spec_from_file_location("_controller", Path(__file__).resolve().parents[2] / "df-session/canonical.py")
_module = module_from_spec(_spec)
_spec.loader.exec_module(_module)
canonical = _module.binary64.canonical
sha = _module.binary64.sha
parse_canonical = _module.binary64.parse


def _unique(entries):
    out = {}
    for key, value in entries:
        if key in out:
            raise ValueError("duplicate-key")
        out[key] = value
    return out


def parse(text):
    if type(text) is not str or len(text.encode("utf-8")) > 1048576:
        raise ValueError("invalid-json")
    try:
        value = json.loads(text, parse_int=float, object_pairs_hook=_unique)
        canonical(value)
    except (TypeError, ValueError, RecursionError):
        raise ValueError("invalid-json") from None
    return value


def canonical_file(data):
    if type(data) is not bytes or len(data) > 1048576:
        raise ValueError("invalid-file")
    return (canonical(parse(data.decode("utf-8"))) + "\n").encode("utf-8")


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.buffer.write(canonical_file(sys.stdin.buffer.read(1048577)))
    except ValueError:
        sys.exit(2)

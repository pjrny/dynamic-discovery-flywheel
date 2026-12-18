"""Canonical JSON for controller interchange. See ENCODING.md for numeric policy."""
import hashlib
import json
import math

_SAFE = 2**53 - 1


def _quote(text):
    text.encode("utf-8", "strict")  # Reject isolated surrogate code points.
    return json.dumps(text, ensure_ascii=False)


def _number(value, wide):
    if type(value) is int:
        if abs(value) <= _SAFE:
            return str(value)
        if not wide or value.bit_length() > 1024:
            raise ValueError("Unsafe integer")
        try:
            converted = float(value)
        except OverflowError:
            raise ValueError("Integer outside binary64") from None
        if converted != value:
            raise ValueError("Inexact integer conversion")
        value = converted
    if not math.isfinite(value):
        raise ValueError("Nonfinite value")
    if not value:
        return "0"
    if value.is_integer() and abs(value) <= _SAFE:
        return str(int(value))
    if value.is_integer() and not wide:
        raise ValueError("Unsafe integral value")

    # CPython produces a shortest round-trip decimal for binary64. Keep its
    # significand and apply the ECMAScript display cutoffs and exponent syntax.
    mantissa, marker, exponent = repr(abs(value)).partition("e")
    if not marker:
        return repr(value).removesuffix(".0")
    power = int(exponent)
    sign = "-" if value < 0 else ""
    if power < -6 or power >= 21:
        return f"{sign}{mantissa}e{power:+d}"
    digits = mantissa.replace(".", "")
    point = power + 1
    if point <= 0:
        return sign + "0." + "0" * -point + digits
    if point >= len(digits):
        return sign + digits + "0" * (point - len(digits))
    return sign + digits[:point] + "." + digits[point:]


def _encode(value, wide):
    parents = set()

    def write(item):
        if item is None:
            return "null"
        if type(item) is bool:
            return "true" if item else "false"
        if type(item) is str:
            return _quote(item)
        if type(item) in (int, float):
            return _number(item, wide)
        if type(item) not in (dict, list):
            raise TypeError("Unsupported canonical JSON value")
        if len(parents) >= 128 or id(item) in parents:
            raise ValueError("Cyclic or overly nested JSON")
        parents.add(id(item))
        if type(item) is list:
            result = "[" + ",".join(write(part) for part in item) + "]"
        else:
            if not all(type(key) is str for key in item):
                raise TypeError("JSON keys must be strings")
            keys = sorted(item, key=lambda text: text.encode("utf-16-be"))
            fields = (_quote(key) + ":" + write(item[key]) for key in keys)
            result = "{" + ",".join(fields) + "}"
        parents.remove(id(item))
        return result

    return write(value)


def _decode(text, wide):
    if type(text) is not str:
        raise TypeError("Expected JSON text")
    try:
        value = json.loads(text, parse_int=float if wide else int)
    except (ValueError, RecursionError):
        raise ValueError("Invalid JSON") from None
    # Exact re-encoding also rejects duplicate keys and lossy decimal spellings.
    if _encode(value, wide) != text:
        raise ValueError("Noncanonical JSON")
    return value


def _digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical(value):
    return _encode(value, False)


def parse(text):
    return _decode(text, False)


def sha(value):
    return _digest(canonical(value))


class _Binary64:
    @staticmethod
    def canonical(value):
        return _encode(value, True)

    @staticmethod
    def parse(text):
        return _decode(text, True)

    @staticmethod
    def sha(value):
        return _digest(_encode(value, True))


binary64 = _Binary64()

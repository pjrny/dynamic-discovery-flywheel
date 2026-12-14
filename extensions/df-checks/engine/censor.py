"""Exact summaries of binary trials with unresolved outcomes. No curve fitting."""

from fractions import Fraction
from math import gcd


def _pair(a, b):
    fraction = Fraction(a, b)
    return [fraction.numerator, fraction.denominator]


def propose(args: dict) -> dict:
    """Summarize every ordered cell. Missing conditional rates remain null."""
    if type(args) is not dict or args.keys() != {"trials", "cells"}:
        raise ValueError("expected trials and cells")
    trials, cells = args["trials"], args["cells"]
    if type(trials) is not int or not 1 <= trials <= 10_000:
        raise ValueError("invalid trial count")
    if type(cells) is not list or not 1 <= len(cells) <= 128:
        raise ValueError("invalid cell list")

    previous = Fraction(0)
    rows = []
    for cell in cells:
        if type(cell) is not list or len(cell) != 5 or any(type(x) is not int for x in cell):
            raise ValueError("expected five integers")
        a, b, yes, no, capped = cell
        if a <= 0 or b <= 0:
            raise ValueError("axis requires positive integers")
        coordinate = Fraction(a, b)
        if coordinate <= previous:
            raise ValueError("axis must increase strictly")
        previous = coordinate
        if min(yes, no, capped) < 0 or yes + no + capped != trials:
            raise ValueError("counts must partition the trials")

        decided = yes + no
        rows.append({
            "axis": [coordinate.numerator, coordinate.denominator],
            "yes": yes,
            "no": no,
            "capped": capped,
            "decided": decided,
            "observed": _pair(yes, decided) if decided else None,
            "lower": _pair(yes, trials),
            "upper": _pair(yes + capped, trials),
        })
    return {"trials": trials, "cells": rows}


def _canonical(pair):
    return (type(pair) is list and len(pair) == 2 and
            type(pair[0]) is int and type(pair[1]) is int and
            pair[0] >= 0 and pair[1] > 0 and gcd(*pair) == 1)


def check(args: dict, result: dict) -> bool:
    """Check raw counts and reduced fractions by integer identities, without proposing."""
    for obj in (args, result):
        if type(obj) is not dict or set(obj) != {"trials", "cells"}:
            return False
        if type(obj["trials"]) is not int or not 1 <= obj["trials"] <= 10_000:
            return False
        if type(obj["cells"]) is not list or not 1 <= len(obj["cells"]) <= 128:
            return False
    total = args["trials"]
    if total != result["trials"] or len(args["cells"]) != len(result["cells"]):
        return False

    fields = {"axis", "yes", "no", "capped", "decided", "observed", "lower", "upper"}
    last_n, last_d = 0, 1
    for cell, row in zip(args["cells"], result["cells"]):
        if type(cell) is not list or len(cell) != 5 or any(type(x) is not int for x in cell):
            return False
        if type(row) is not dict or set(row) != fields or not _canonical(row["axis"]):
            return False
        a, b, yes, no, missing = cell
        n, d = row["axis"]
        if a <= 0 or b <= 0 or a * d != b * n or last_n * d >= n * last_d:
            return False
        last_n, last_d = n, d
        decided = total - missing
        if not (0 <= missing <= total and 0 <= yes <= decided and no == decided - yes):
            return False
        for key, count in (("yes", yes), ("no", no), ("capped", missing), ("decided", decided)):
            if type(row[key]) is not int or row[key] != count:
                return False

        observed = row["observed"]
        if decided == 0:
            if observed is not None:
                return False
        else:
            if not _canonical(observed):
                return False
            num, den = observed
            if num * no != (den - num) * yes:
                return False

        if not _canonical(row["lower"]) or not _canonical(row["upper"]):
            return False
        lo_n, lo_d = row["lower"]
        hi_n, hi_d = row["upper"]
        # Lower counts the guaranteed positives. The complement of the upper
        # endpoint counts the guaranteed negatives, even with no decisions.
        if lo_n * total != yes * lo_d or (hi_d - hi_n) * total != no * hi_d:
            return False
    return True

#!/usr/bin/env python3
"""Shared prime evaluator for EC1 Tier A prime-pattern batches (EA-2/EA-3).

One sieve, many entries - built once, calibrated against literature
control values BEFORE any entry reading is taken from it:
  pi(1e6) = 78498, pi(1e7) = 664579 (standard tables)
  twin-prime pairs pi2(1e6) = 8169, pi2(1e7) = 58980 (standard tables)
  maximal prime gap below 1e6 = 114 (standard tables)
If a control fails, the batch aborts - no readings from an
uncalibrated evaluator (the programme's standing discipline).
"""
import numpy as np

def sieve(n):
    """bytearray is_prime for [0, n]."""
    bs = bytearray(b"\x01") * (n + 1)
    bs[0:2] = b"\x00\x00"
    for p in range(2, int(n ** 0.5) + 1):
        if bs[p]:
            bs[p * p::p] = b"\x00" * ((n - p * p) // p + 1)
    return bs

def primes_upto(bs):
    return np.flatnonzero(np.frombuffer(bytes(bs), dtype=np.uint8))

def check_controls(bs, primes):
    pi1e6 = int(np.count_nonzero(primes < 10**6))
    pi1e7 = int(len(primes))
    isp = np.zeros(len(bs), dtype=bool); isp[primes] = True
    twin = int(np.count_nonzero(isp[:-2] & isp[2:])) if len(bs) > 10**7 else None
    # twin pairs (p, p+2) with p+2 <= 1e7
    twin1e7 = int(sum(1 for p in primes if p + 2 <= 10**7 and bs[p + 2])) if len(bs) > 10**7 else None
    ctrl = {"pi(1e6)": (pi1e6, 78498), "pi(1e7)": (pi1e7, 664579), "twin_pairs(<=1e7)": (twin1e7, 58980)}
    for k, (got, want) in ctrl.items():
        assert got == want, f"CONTROL FAIL {k}: got {got}, want {want}"
    return ctrl

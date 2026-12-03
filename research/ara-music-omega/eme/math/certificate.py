#!/usr/bin/env python3
"""Exact rational enclosures for the first N prime modes and the infinite tail."""
import argparse
from fractions import Fraction as F
from functools import lru_cache
import json
from math import isqrt
import re

VERSION = "eme-rational-enclosure/1"
N_MAX, TIMES_MAX = 64, 24
NORM_MAX = 10**6
_DIGITS_MIN, _DIGITS_MAX = 2, 12


def Q(t):
    if type(t) in (int, F):
        x = F(t)
    elif (type(t) is str
          and re.fullmatch(r"[+-]?[0-9]{1,24}(?:/[1-9][0-9]{0,23})?", t)):
        x = F(t)
    else:
        raise ValueError("times must be bounded rational values, not floats")
    if abs(x) > NORM_MAX or max(abs(x.numerator), x.denominator) >= 10**24:
        raise ValueError("rational outside certificate cap")
    return x


@lru_cache(maxsize=65)
def _primes(n):
    out = []
    p = 2
    while len(out) < n:
        if all(p % q for q in out if q*q <= p):
            out.append(p)
        p += 1
    return tuple(out)


def _nearest(x):
    y = x + F(1, 2)
    return y.numerator // y.denominator


def _floor(x):
    return x.numerator // x.denominator


def _ceil(x):
    return -_floor(-x)


def _bounds_grid(lo, hi, scale):
    return [_floor(lo*scale), _ceil(hi*scale)]


def _atan_reciprocal(x, n):
    a = sum((F((-1)**j, (2*j+1)*x**(2*j+1)) for j in range(n)), F(0))
    b = a + F((-1)**n, (2*n+1)*x**(2*n+1))
    return min(a, b), max(a, b)


@lru_cache(maxsize=1)
def _pi():
    # Machin identity and alternating-series endpoints, independent of system libm.
    x0, x1 = _atan_reciprocal(5, 32)
    y0, y1 = _atan_reciprocal(239, 32)
    return 16*x0 - 4*y1, 16*x1 - 4*y0


@lru_cache(maxsize=128)
def _sqrt_floor(p, scale):
    return isqrt(p*scale*scale)


def _product(a, b):
    x = [u*v for u in a for v in b]
    return min(x), max(x)


def _series(z, parity, threshold):
    # Taylor polynomial with parity exponents parity, parity+2, ...
    # Adding the adjacent zero coefficient gives an exact Lagrange remainder bound.
    step = z*z
    term = z if parity else F(1)
    acc, k = term, parity
    while True:
        term = -term * step / ((k+1)*(k+2))
        if abs(term) <= threshold:
            return acc, abs(term)
        acc += term
        k += 2


def _mode(p, t, digits):
    if not t:
        return (F(1), F(1)), (F(0), F(0))
    scale = 10**(digits+12)
    q = _sqrt_floor(p, scale)
    s0, s1 = sorted((F(q,scale)*t, F(q+1,scale)*t))
    subtract = _nearest((s0+s1)/2)
    pl, ph = _pi()
    z0, z1 = _product((s0-subtract, s1-subtract), (2*pl, 2*ph))
    center = F(_nearest((z0+z1)*scale/2), scale)
    radius = max(abs(center-z0), abs(center-z1))
    result = []
    for parity in (0, 1):
        midpoint, rem = _series(center, parity, F(1, 10**(digits+8)))
        lo = max(F(-1), midpoint-rem-radius)
        hi = min(F(1), midpoint+rem+radius)
        l, h = _bounds_grid(lo, hi, scale)
        result.append((F(l,scale), F(h,scale)))
    return tuple(result)


def _enclosure(times, n, digits):
    primes = _primes(n)
    weights = tuple(F(1, 2**k) for k in range(1, n+1))
    tail = F(1, 2**n)
    assert sum(weights) + tail == 1
    scale = 10**digits
    samples = []
    for t in times:
        component = [[F(0), F(0)], [F(0), F(0)]]
        for p, weight in zip(primes, weights):
            for dest, bound in zip(component, _mode(p, t, digits)):
                dest[0] += weight * bound[0]
                dest[1] += weight * bound[1]
        partial = [_bounds_grid(lo, hi, scale) for lo, hi in component]
        limit = [_bounds_grid(max(F(-1), lo-tail), min(F(1), hi+tail), scale)
                 for lo, hi in component]
        samples.append({"t": str(t), "partial": partial, "limit": limit})
    return {"scheme": VERSION, "N": n, "digits": digits, "scale": scale,
            "first_primes": list(primes), "weights": list(map(str, weights)),
            "weight_sum": str(sum(weights)), "analytic_complex_tail": str(tail),
            "samples": samples}


def make_certificate(times, N, digits=8):
    """Generate tight outward decimal-grid (Re,Im) enclosures; input times are exact."""
    if type(N) is not int or not 0 <= N <= N_MAX:
        raise ValueError("N outside certificate cap")
    if type(digits) is not int or not _DIGITS_MIN <= digits <= _DIGITS_MAX:
        raise ValueError("digits outside certificate cap")
    if type(times) not in (tuple, list) or not 1 <= len(times) <= TIMES_MAX:
        raise ValueError("number of samples outside certificate cap")
    q = list(map(Q, times))
    if len(q) != len(set(q)):
        raise ValueError("duplicate samples")
    return _enclosure(q, N, digits)


# The verifier is a separately implemented module with no producer imports.
from independent import verify_certificate


def _object(pairs):
    out = {}
    for key, val in pairs:
        if key in out:
            raise ValueError("duplicate certificate key")
        out[key] = val
    return out


def main():
    p = argparse.ArgumentParser()
    commands = p.add_subparsers(dest="command", required=True)
    make = commands.add_parser("make")
    make.add_argument("N", type=int)
    make.add_argument("times", nargs="+")
    make.add_argument("--digits", type=int, default=8)
    verify = commands.add_parser("verify")
    verify.add_argument("receipt")
    opts = p.parse_args()
    try:
        if opts.command == "make":
            print(json.dumps(make_certificate(opts.times, opts.N, opts.digits), indent=2))
            return 0
        with open(opts.receipt, "rb") as f:
            raw = f.read(65537)
        if len(raw) <= 65536 and verify_certificate(json.loads(raw, object_pairs_hook=_object)):
            print("verified")
            return 0
    except (TypeError, ValueError, OSError, RecursionError) as exc:
        if opts.command == "make":
            p.error(str(exc))
    print("invalid")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

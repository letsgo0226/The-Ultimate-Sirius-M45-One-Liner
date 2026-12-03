"""Independent verifier: no imports from the certificate producer or PMR code."""
from fractions import Fraction as R
from math import factorial, isqrt
from functools import lru_cache
import re

SCHEME = "eme-rational-enclosure/1"
MAX_SAMPLES = 24


def _rational(s):
    if type(s) is not str or re.fullmatch(r"-?[0-9]{1,24}(?:/[1-9][0-9]{0,23})?", s) is None:
        raise ValueError("bad rational")
    x = R(s)
    if str(x) != s or abs(x) > 10**6:
        raise ValueError("bad rational")
    return x


def _prime_sequence(n):
    out = []
    for x in range(2, 400):
        if len(out) == n:
            break
        if not any(x % d == 0 for d in range(2, isqrt(x)+1)):
            out.append(x)
    return out


@lru_cache(maxsize=1)
def _pi_enclosure():
    # An even Taylor degree partial sum in arctan's alternating sequence is
    # an upper bound. Bound the error by the first omitted term.
    def atan(x):
        v = sum(R((-1)**j, (2*j+1)*x**(2*j+1)) for j in range(49))
        return v - R(1, 99*x**99), v
    a,b = atan(5)
    c,d = atan(239)
    return 16*a - 4*d, 16*b - 4*c


def _wrapped_turns(p, t, precision):
    # Integer square-root brackets the frequency. Homogeneous phase can be
    # reduced by ANY integral number of cycles without changing sin/cos.
    l = isqrt(p*precision**2)
    a = R(l,precision)*t
    b = R(l+1,precision)*t
    a,b = min(a,b), max(a,b)
    whole = (a+b)/2 + R(1,2)
    nearest = whole.numerator//whole.denominator
    return a-nearest, b-nearest


def _poly_at(x, odd):
    # Compute via direct powers and factorials, rather than the producer's
    # recurrent terms. Use Lagrange's uniform derivative bound of 1.
    powers = range(int(odd), 48, 2)
    poly = sum(((-1)**(d//2)*x**d / factorial(d) for d in powers), R(0))
    next_degree = 49 if odd else 48
    return poly, abs(x)**next_degree/factorial(next_degree)


def _term_bounds(p, t, digits):
    precision = 10**(digits + 21)
    a,b = _wrapped_turns(p, t, precision)
    c,d = _pi_enclosure()
    phases = [2*v*w for v in (a,b) for w in (c,d)]
    lo,hi = min(phases), max(phases)
    near = (lo+hi)/2 + R(1,2*precision)
    x = R((near*precision).__floor__(), precision)
    margin = max(abs(x-lo), abs(x-hi))
    for odd in (False, True):
        middle,error = _poly_at(x, odd)
        yield max(R(-1), middle - error - margin), min(R(1), middle + error + margin)


def _point_bounds(primes, t, digits):
    if t == 0:
        mass = 1 - R(1, 2**len(primes))
        return [(mass, mass), (R(0), R(0))]
    # Snap the stronger per-mode bounds outwards to a fine shared grid
    # before summing so unrelated denominators cannot grow across terms.
    scale = 10**(digits+20)
    acc = [[R(0),R(0)] for _ in range(2)]
    for k,p in enumerate(primes, 1):
        for pair, (lo,hi) in zip(acc, _term_bounds(p,t,digits)):
            pair[0] += R((lo*scale).__floor__(), scale * 2**k)
            pair[1] += R((hi*scale).__ceil__(), scale * 2**k)
    return acc


def _boxes(raw, expected, scale, tail=R(0)):
    if type(raw) is not list or len(raw) != 2:
        return False
    for axis, (lo,hi) in zip(raw, expected):
        if (type(axis) is not list or len(axis) != 2
                or any(type(k) is not int or abs(k) > scale for k in axis)):
            return False
        a,b = (R(k,scale) for k in axis)
        x,y = max(-1,lo-tail), min(1,hi+tail)
        if a > x or b < y or b-a > 2*tail + R(3,scale):
            return False
    return True


def verify_certificate(c):
    """Accept narrowly certified component boxes, never just producer metadata."""
    try:
        keys = "scheme N digits scale first_primes weights weight_sum analytic_complex_tail samples"
        if type(c) is not dict or set(c) != set(keys.split()) or c["scheme"] != SCHEME:
            return False
        n,d = c["N"], c["digits"]
        if type(n) is not int or type(d) is not int or not (0 <= n <= 64 and 2 <= d <= 12):
            return False
        scale = 10**d
        if type(c["scale"]) is not int or c["scale"] != scale:
            return False
        primes = _prime_sequence(n)
        if c["first_primes"] != primes or any(type(x) is not int for x in c["first_primes"]):
            return False
        if c["weights"] != [str(R(1, 2**k)) for k in range(1,n+1)]:
            return False
        tail = R(1,2**n)
        if c["weight_sum"] != str(1-tail) or c["analytic_complex_tail"] != str(tail):
            return False
        if type(c["samples"]) is not list or not 1 <= len(c["samples"]) <= MAX_SAMPLES:
            return False
        times = set()
        for row in c["samples"]:
            if type(row) is not dict or set(row) != {"t","partial","limit"}:
                return False
            t = _rational(row["t"])
            if t in times:
                return False
            times.add(t)
            expected = _point_bounds(primes,t,d)
            if (not _boxes(row["partial"], expected, scale)
                    or not _boxes(row["limit"], expected, scale, tail)):
                return False
        return True
    except (KeyError, TypeError, ValueError, RecursionError):
        return False

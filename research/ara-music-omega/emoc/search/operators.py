"""EMOC's 15 versioned exact surrogate operators, each emitting 32 score events."""
from math import isqrt
import json

BASE = 4096
WINDOW = 32
PITCHES = (60, 62, 64, 67, 69, 72, 74, 76)
FIRST32 = (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,
           59,61,67,71,73,79,83,89,97,101,103,107,109,113,127,131)

# Each parameter list is a public, reproducible finite domain, not a fitted result.
GRID = {
    "prime-sqrt": ((1,), (3,), (5,)),
    "golden-rotation": ((1,0), (2,1043), (3,2137)),
    "complex-field": ((1,1,2), (3,4,5), (4,-3,5)),
    "log-spiral": ((17,16,1), (33,32,2), (65,64,3)),
    "recursive-grammar": (("AB","AAB"), ("AB","ABA"), ("BA","ABB")),
}
IDS = tuple(f"{family}/{i}" for family in GRID for i in range(3))


def _pick(identifier):
    if type(identifier) is not str or identifier not in IDS:
        raise ValueError("not in declared candidate universe")
    family, variant = identifier.split("/")
    return family, GRID[family][int(variant)]


def descriptor(identifier):
    family, parameters = _pick(identifier)
    return json.dumps([family,list(parameters)], ensure_ascii=True, separators=(",",":")).encode("ascii")


def exact_trace(identifier):
    """Public integer trace model, not a floating approximation error assertion."""
    f, p = _pick(identifier)
    if f == "prime-sqrt":
        stride, = p
        return tuple(isqrt(q*(stride*BASE)**2) % BASE for q in FIRST32)
    if f == "golden-rotation":
        m, start = p
        theta = (isqrt(5*BASE**2)-BASE)//2
        return tuple((start + k*m*theta) % BASE for k in range(WINDOW))
    if f == "complex-field":
        a,b,d = p
        x,y = BASE//2, BASE//7
        out = []
        for _ in range(WINDOW):
            out.append(((x+y+2*BASE)//2) % BASE)
            x,y = (a*x-b*y)//d, (b*x+a*y)//d
        return tuple(out)
    if f == "log-spiral":
        a,b,w = p
        u,v = 1,8
        out = []
        for k in range(WINDOW):
            out.append((BASE//2 + (u*BASE*(1,0,-1,0)[(k*w)%4])//v) % BASE)
            u,v = u*a,v*b
        return tuple(out)
    a,b = p
    word = "A"
    while len(word) < WINDOW:
        word = "".join(a if letter=="A" else b for letter in word)
    out = []
    for k in range(WINDOW):
        edge = word[max(k-1,0):k+2].ljust(3,"A")
        bucket = sum((letter=="B") << i for i,letter in enumerate(edge))
        out.append((2*bucket+1)*BASE//16)
    return tuple(out)


def score_events(identifier):
    """Return exactly 32 (MIDI pitch, duration in grid ticks) pairs."""
    x = exact_trace(identifier)
    return tuple((PITCHES[t*len(PITCHES)//BASE],
                  1+((t*19//BASE+prior*7//BASE) % 3))
                 for t,prior in zip(x, x[:1]+x[:-1]))


def resources(identifier):
    """Exact declared operator descriptor bytes, primitive counts and peak slots."""
    f,p = _pick(identifier)
    # All modes include event formation: 8 modeled operations/slot, 1 extra slot.
    if f == "prime-sqrt":
        return len(descriptor(identifier)), 32*(4+8)+2, 5+1
    if f == "golden-rotation":
        return len(descriptor(identifier)), 32*(4+8)+5, 4+1
    if f == "complex-field":
        return len(descriptor(identifier)), 32*(13+8)+2, 6+1
    if f == "log-spiral":
        return len(descriptor(identifier)), 32*(9+8)+2, 6+1
    a,b=p
    word = "A"
    symbols, peak = 0, 0
    while len(word)<WINDOW:
        nxt = "".join(a if ch=="A" else b for ch in word)
        symbols += len(word)+len(nxt)
        peak = max(peak,len(word)+len(nxt))
        word = nxt
    return len(descriptor(identifier)), symbols + 32*(8+8), peak+4+1

"""Injective symbolic rhythm encoding; independent of Ψ and aesthetic quality."""

def beat_code(n):
    """Return per-tick gate bits; 1000=start, 1000=zero, 1010=one, 1110=end."""
    if type(n) is not int or n < 0:
        raise ValueError("index must be a nonnegative integer")
    # Position 0 is framing; no leading zero bits are used except for n=0.
    data = bin(n)[2:]
    return (1,0,0,0) + tuple(x for b in data for x in (1,0,int(b),0)) + (1,1,1,0)

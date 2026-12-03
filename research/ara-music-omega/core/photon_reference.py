"""Two-mode coherent coupler analogue; exact digital comparison, no optics."""
from fractions import Fraction as F
import random


def phase_map(phase):
    return [(1, 0), (0, 1), (-1, 0), (0, -1)][phase]


def factored(a, b, phase):
    """H diag(1,z) H; the two unitary 1/sqrt(2) factors cancel to 1/2."""
    r,i=phase_map(phase)
    s,d=a+b,a-b
    return ((F(s+r*d,2),F(i*d,2)),(F(s-r*d,2),F(-i*d,2)))


def direct(a, b, phase):
    """Expand the transfer matrix and evaluate both complex outputs."""
    r,i=phase_map(phase)
    h,j,k,l=F(1+r,2),F(i,2),F(1-r,2),F(-i,2)
    return ((h*a+k*b,j*a+l*b),(k*a+h*b,l*a+j*b))


def compare(frames):
    count=0
    for a,b in frames:
        for phase in range(4):
            reference=direct(a,b,phase)
            simulated=factored(a,b,phase)
            if simulated != reference or sum(r*r+i*i for r,i in simulated) != a*a+b*b:
                raise ValueError((a,b,phase))
            count+=1
    return count


if __name__ == "__main__":
    rng=random.Random(1620)
    count=compare((rng.randrange(-32768,32768),rng.randrange(-32768,32768))
                  for _ in range(1024))
    print(f"{count} exact phase/frame comparisons; power conserved in the model")

"""Exact finite domain and algebraic reduction. Standard library only."""
from dataclasses import dataclass
from math import isqrt


def cube_root(n):
    """Floor real cube root for a signed integer."""
    if n < 0:
        r = cube_root(-n)
        return -r if r**3 == -n else -r-1
    lo, hi = 0, 1 << ((n.bit_length()+2)//3)
    hi += 1
    while hi-lo > 1:
        m = (lo+hi)//2
        if m**3 <= n: lo=m
        else: hi=m
    return lo


@dataclass(frozen=True)
class PairBlock:
    k: int
    B: int
    d: int
    z: int
    h0: int

    @property
    def hs(self): return tuple(self.h0+2*j for j in range(4))
    @property
    def eligible(self): return tuple(int(h<=2*self.B-abs(self.d)) for h in self.hs)
    @property
    def target(self): return 4*(self.k-self.z**3)-self.d**3
    @property
    def bound(self): return abs(3*self.d)*self.hs[-1]**2 + abs(self.target)


def prepare(k,B,d,z):
    """None: impossible by interval/sign; else four distinct nonnegative h.
    Does not test equality, exact square status, or divisibility of numerator.
    d=0 is handled separately, since its fiber may contain multiple witnesses.
    """
    if B<0 or not -2*B<=d<=2*B or not -B<=z<=B or d==0:
        raise ValueError('invalid nonzero-d pair')
    target=4*(k-z**3)-d**3
    R=target//(3*d)  # floor even for negative divisor
    if R<0: return None
    h=isqrt(R); parity=d%2; H=2*B-abs(d)
    if h<parity or h>H: return None
    i=(h-parity)//2
    return PairBlock(k,B,d,z,parity+8*(i//4))


def size(B):
    if B<0: raise ValueError('negative B')
    return (4*B+1)*(2*B+1)


def decode(B,i):
    if not 0<=i<size(B): raise ValueError('pair index out of range')
    d,z=divmod(i,2*B+1)
    return d-2*B,z-B


def encode(B,d,z):
    if not -2*B<=d<=2*B or not -B<=z<=B: raise ValueError('pair out of range')
    return (d+2*B)*(2*B+1)+z+B


def classical_pair(k,B,d,z):
    """Independent reference: return a canonical witness or None."""
    if not -2*B<=d<=2*B or not -B<=z<=B: raise ValueError('pair out of range')
    if d==0: return (0,0,z) if z**3==k else None
    T=4*(k-z**3)-d**3
    R,rem=divmod(T,3*d)
    if rem or R<0: return None
    h=isqrt(R)
    if h*h!=R or (h-d)%2 or h>2*B-abs(d): return None
    x,y=(d+h)//2,(d-h)//2
    assert max(abs(x),abs(y),abs(z))<=B and x**3+y**3+z**3==k
    return x,y,z

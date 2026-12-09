"""Tri-state controller: positive, negative, or inconclusive (None)."""
from .core import size,decode,prepare,classical_pair
from .quantum import segments,ideal_segment


def pair_bit(k,B,d,z,evaluator=ideal_segment):
    if k%9 in (4,5) or abs(k)>3*B**3:return 0
    if d==0:return int(z**3==k)
    block=prepare(k,B,d,z)
    if block is None:return 0
    unknown=False
    for seg in segments(block):
        bit=evaluator(seg)
        if bit==0:return 0
        if bit is None:unknown=True
        elif bit!=1:raise ValueError('invalid segment bit')
    return None if unknown else 1


def interval(k,B,lo=0,hi=None,evaluator=ideal_segment,max_pairs=None):
    """Half-open [lo,hi). Zero only after complete coverage or global obstruction."""
    if hi is None:hi=size(B)
    if not 0<=lo<=hi<=size(B):raise ValueError('invalid interval')
    if max_pairs is not None and max_pairs<0:raise ValueError('invalid pair cap')
    if k%9 in (4,5) or abs(k)>3*B**3:return 0
    unknown=False
    for offset,i in enumerate(range(lo,hi)):
        if max_pairs is not None and offset>=max_pairs:return None
        d,z=decode(B,i);b=pair_bit(k,B,d,z,evaluator)
        if b==1:return 1
        if b is None:unknown=True
    return None if unknown else 0


def bisect_known_positive(lo,hi,decide):
    """Requires a true positive for the full nonempty interval; ideal oracle.
    Returns index and query count, or None if a subquery is inconclusive.
    """
    if lo>=hi:raise ValueError('empty interval')
    calls=0
    while hi-lo>1:
        mid=(lo+hi)//2;bit=decide(lo,mid);calls+=1
        if bit==1:hi=mid
        elif bit==0:lo=mid
        elif bit is None:return None,calls
        else:raise ValueError('invalid decision bit')
    return lo,calls


def recover(k,B,i):
    """Independent exact verification; never accept an unverified noisy positive."""
    return classical_pair(k,B,*decode(B,i))

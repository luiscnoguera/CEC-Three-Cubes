import unittest, random
from itertools import product
from math import ceil,log2
from fractions import Fraction
from cec3c.core import *
from cec3c.quantum import *
from cec3c.search import *
from cec3c.ibm import majority

class Tests(unittest.TestCase):
    def test_exhaustive_reduction(self):
        count=0
        for B in range(5):
            refs={}
            for x,y,z in product(range(-B,B+1),repeat=3):
                refs.setdefault((x**3+y**3+z**3,x+y,z),(x,y,z))
            for k in range(-3*B**3-1,3*B**3+2):
                for i in range(size(B)):
                    d,z=decode(B,i)
                    self.assertEqual(encode(B,d,z),i)
                    ref=(k,d,z) in refs
                    self.assertEqual(classical_pair(k,B,d,z) is not None,ref)
                    if d:
                        b=prepare(k,B,d,z)
                        hit=bool(b and any(ok and 3*d*h*h==b.target for h,ok in zip(b.hs,b.eligible)))
                        self.assertEqual(hit,ref)
                    count+=1
        print('Exhaustive pair reduction and index coverage:',count)

    def test_all_local_oracles(self):
        # All possible 2-input Boolean functions are compiled without a full-solution table.
        for bits in product((0,1),repeat=4):
            for t in (0,1):
                gs=load(Feature(bits,t,'test'),2)
                for j in range(4):
                    for b in (0,1):
                        self.assertEqual(apply_basis(gs,j|(b<<2)),j|((b^int(bits[j]==t))<<2))
        # All 5 promise patterns: no mark, or any one of four marks.
        for mark in [None,0,1,2,3]:
            f=Feature(tuple(int(j==mark) for j in range(4)),1,'test')
            self.assertEqual(exact_probability(circuit((f,))),int(mark is not None))
        print('256 ANF basis cases and 5 exact Grover promise cases passed.')

    def test_segments(self):
        rng=random.Random(2026);blocks=[]
        for _ in range(250):
            B=rng.randint(1,100);x,y,z=(rng.randint(-B,B) for _ in range(3));d=x+y
            if not d:continue
            k=x**3+y**3+z**3+rng.choice((0,0,1,-1,3))
            b=prepare(k,B,d,z)
            if b:blocks.append(b)
        # Documented known solutions, including large signed coefficients.
        for k,xyz in [(3,(1,1,1)),(33,(8866128975287528,-8778405442862239,-2736111468807040)),(42,(-80538738812075974,80435758145817515,12602123297335631)),(3,(569936821221962380720,-569936821113563493509,-472715493453327032))]:
            x,y,z=xyz; self.assertEqual(x**3+y**3+z**3,k)
            b=prepare(k,max(map(abs,xyz)),x+y,z);self.assertIsNotNone(b);blocks.append(b)
        n=ng=oracle_inputs=0;maxg=0;max2=0;maxseg=0
        for b in blocks:
            hits=[]
            segs=segments(b);maxseg=max(maxseg,len(segs))
            for seg in segs:
                matches=[int(all(f.bits[j]==f.target for f in seg)) for j in range(4)]
                self.assertLessEqual(sum(matches),1)
                U=oracle(seg)
                for j,t in product(range(4),(0,1)):
                    self.assertEqual(apply_basis(U,j|(t<<PRED)),j|((t^matches[j])<<PRED));oracle_inputs+=1
                gs=circuit(seg);p=exact_probability(gs);self.assertEqual(p,sum(matches));hits.append(int(p));n+=1
                maxg=max(maxg,len(gs));max2=max(max2,sum(6 if g[0]=='ccx' else 1 if g[0]=='cx' else 0 for g in gs))
            self.assertEqual(all(hits),classical_pair(b.k,b.B,b.d,b.z) is not None)
        print(f'{len(blocks)} prepared blocks, {n} exact segments, {oracle_inputs} reversible oracle inputs; max {maxg} gates, {max2} CX equivalents (before routing), {maxseg} segments/block.')

    def test_search(self):
        for B in (0,1,2,3):
            ks={x**3+y**3+z**3 for x,y,z in product(range(-B,B+1),repeat=3)}
            for k in [-20,-5,-4,-3,0,1,2,3,4,5,6,8,10,19,114]:
                b=interval(k,B);self.assertEqual(b,int(k in ks))
                if b:
                    i,calls=bisect_known_positive(0,size(B),lambda l,h:interval(k,B,l,h))
                    self.assertLessEqual(calls,(size(B)-1).bit_length());self.assertIsNotNone(recover(k,B,i))
        self.assertIsNone(interval(114,10,max_pairs=0))
        self.assertEqual(interval(4,10,max_pairs=0),0)
        self.assertEqual(majority({'1':97,'0':3}),1)
        self.assertIsNone(majority({'1':50,'0':50}))
        self.assertIsNone(majority({'1':96,'0':4},Fraction(97,100)))
        self.assertIsNone(bisect_known_positive(0,4,lambda l,h:None)[0])
        print('60 finite searches, positive bisections, bounds, majority, and inconclusive paths passed.')

if __name__=='__main__':unittest.main(verbosity=2)

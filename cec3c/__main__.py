import argparse,json
from fractions import Fraction
from pathlib import Path
from .core import size,encode,prepare,classical_pair,decode
from .quantum import segments,circuit,qasm,ideal_segment
from .search import interval,pair_bit,bisect_known_positive,recover
from .ibm import IBM


def main():
    p=argparse.ArgumentParser(description='CEC-3C: finite three-cubes decision; no unbounded zero claim')
    p.add_argument('k',type=int);p.add_argument('B',type=int)
    p.add_argument('--pair',nargs=2,type=int,metavar=('D','Z'))
    p.add_argument('--lo',type=int,default=0);p.add_argument('--hi',type=int)
    p.add_argument('--max-pairs',type=int,default=10000)
    p.add_argument('--locate',action='store_true')
    p.add_argument('--ibm',action='store_true');p.add_argument('--backend');p.add_argument('--shots',type=int,default=100);p.add_argument('--max-jobs',type=int,default=20)
    p.add_argument('--agreement',default='1/2');p.add_argument('--export-qasm',type=Path);p.add_argument('--copies',type=int,default=1)
    a=p.parse_args();N=size(a.B)
    if a.ibm and a.export_qasm:p.error('choose export or hardware')
    if a.copies!=1 and not a.export_qasm:p.error('--copies applies to QASM export only')
    if a.export_qasm:
        if a.pair is None:p.error('export requires --pair')
        d,z=a.pair;encode(a.B,d,z)
        b=prepare(a.k,a.B,d,z) if d else None
        if b is None:print('No segment needed for this pair.');return
        a.export_qasm.mkdir(parents=True,exist_ok=True)
        for i,s in enumerate(segments(b)):(a.export_qasm/f'segment_{i:04d}.qasm').write_text(qasm(circuit(s),a.copies))
        print(json.dumps({'segments':len(segments(b)),'width':9+a.copies-1,'path':str(a.export_qasm)}));return
    ev=IBM(a.backend,a.shots,a.max_jobs,Fraction(a.agreement)) if a.ibm else ideal_segment
    if a.pair:
        i=encode(a.B,*a.pair);lo,hi=i,i+1
    else:lo,hi=a.lo,N if a.hi is None else a.hi
    bit=interval(a.k,a.B,lo,hi,ev,a.max_pairs)
    out={'k':a.k,'B':a.B,'range':[lo,hi],'decision':bit,'model':'statistical hardware; no negative proof' if a.ibm else 'exact ideal simulation','witness':None}
    if a.locate and bit==1:
        i,calls=bisect_known_positive(lo,hi,lambda l,h:interval(a.k,a.B,l,h,ev,a.max_pairs))
        out['bisection_queries']=calls
        if i is not None:out['witness']=recover(a.k,a.B,i)
        if out['witness'] is None:out['decision']=None
    if a.ibm:out['job_ids']=ev.jobs
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()

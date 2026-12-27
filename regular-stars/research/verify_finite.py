"""Rigorous area upper bound for explicit moving-cross paths. Python standard library."""
from caps import extract
from edge_union import merge
from verify import T,require
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json,time,argparse

def one(args):
    d,j,thin=args
    p=[tuple(r)for r in d['polygon']]
    t=time.perf_counter()
    twice,err,allcaps=extract(d,thin,False,j)
    b=merge(p,[h for k,i,h in allcaps])
    return j,twice,b+err,len(allcaps),time.perf_counter()-t
def report(path,workers=1,thin=7000000):
    start=time.perf_counter()
    d=json.loads(Path(path).read_text())
    require(type(thin)==int and thin>24,'cell precision')
    pool=ProcessPoolExecutor(max_workers=workers) if workers>1 else None
    # Each of the 10 rotated and reflected copies is checked against the same polygon P.
    out=(map if pool is None else pool.map)(one,[(d,j,thin)for j in range(10)])
    base=None;add=0;index=0
    for j,b,c,n,sec in out:
        if base is None:base=b
        require(b==base and j==index,'mismatch')
        add+=c;index+=1
        print('copy',j,'merged',n,'convex caps, doubled excess',c,'time',round(sec,2),flush=True)
    if pool:pool.shutdown()
    require(index==10,'missing sectors')
    z=str((base+add)*5).zfill(32)
    print('verified finite area upper bound',z[:-31]+'.'+z[-31:],'seconds',round(time.perf_counter()-start,2),flush=True)
    return base+add
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('cert');ap.add_argument('-j',type=int,default=1)
    ap.add_argument('--rad',type=int,default=7000000)
    a=ap.parse_args()
    report(a.cert,a.j,a.rad)

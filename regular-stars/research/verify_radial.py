"""Exact verification of the half-plane pairings for 5 to 8 unit rays.
Use --generate to recompute the matchings with SciPy. For verification only
the Python standard library and the local integer trig function are needed.
"""
from fractions import Fraction as F
from pathlib import Path
from math import isqrt
import sys,json
from verify import T,unit,require

PATH=Path(__file__).parent/'proofs'/'radial-match.json'
PI=F(314159,100000)
def kernel(n,m,d):
    N=n*m
    require(N%4==0,'need quarter circle')
    # units of one bin, in [0,N/2]. The centre direction can be anywhere
    # in a given bin j. A bin i is separated by >= max(0,dist(i,j)-1).
    ct=[unit(t,N)[0] for t in range(N//2+1)]
    def circ(x):
        y=x%N
        return min(y,N-y)
    cap=[]
    for z in range(N):
        c=ct[max(0,circ(z)-1)]+2
        cap.append(T if c<=d*T else int(T*(d*T/c)**2))
    # Pair equal offsets in the two bins, so the angular difference
    # is exact even though the directions range continuously.
    sep=[]
    for j in range(n):
        b=max(0,min(N//4,(min(j,n-j)-1)*m))
        s=max(0,unit(b,N)[1]-2)
        sep.append(s*s)
    cos=[T+max(0,2-ct[circ(i)]) for i in range(N)]
    return N,cap,sep,cos

def generate(n,m,d):
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    N,cap,sep,cos=kernel(n,m,d)
    k=np.arange(N)
    g=k[:,None]-k[None,:]
    a=np.array(sep,dtype=float)[(k[:,None]//m-k[None,:]//m)%n]
    score=a/np.array(cos,dtype=float)[g%N]
    cap=np.array(cap,dtype=float)
    plans=[]
    for j in range(m//2):
        r=cap[(k-j)%N]
        val=np.minimum(np.minimum(r[:,None],r[None,:]),score)
        i,b=linear_sum_assignment(-val)
        assert np.all(i==k)
        plans.append([int(v) for v in b])
    return plans

def check(n,info):
    m=info['m'];d=F(info['d'])
    require(n in (5,6,7,8) and 0<d<F(1,2) and type(m)==int and 1<=m<=1000 and m%2==0,'bad parameters')
    N,cap,sep,cos=kernel(n,m,d)
    require(len(info['plans'])==m//2,'direction bins')
    low=10**100
    for j,perm in enumerate(info['plans']):
        require(len(perm)==N and all(type(b)==int for b in perm) and sorted(perm)==list(range(N)),'not permutation')
        total=0
        for i,b in enumerate(perm):
            q=sep[(i//m-b//m)%n]//cos[(i-b)%N]
            total+=min(q,cap[(i-j)%N],cap[(b-j)%N])
        low=min(low,total)
    big=PI*low/(N*T)
    root=F(isqrt(int((1-d*d/3)*T*T)),T)
    require(root>d and root**2<=1-d*d/3,'incorrect root')
    core=PI*(root-d)**2
    annulus=PI*(1-F(1,n))*(1-4*d*d)
    b=min(big,core,annulus)
    print('n',n,'d',str(d),'large D, core, annulus, min',*[int(x*10**7)/10**7 for x in (big,core,annulus,b)],flush=True)
    return b
def main():
    if '--generate' in sys.argv:
        db={}
        for n,m,d in [(5,80,'0.34'),(6,72,'0.33'),(7,76,'0.33'),(8,64,'0.32')]:
            db[str(n)]=dict(m=m,d=d,plans=generate(n,m,F(d)))
            check(n,db[str(n)])
        PATH.write_text(json.dumps(db,separators=(',',':')),encoding='utf-8')
    else:
        db=json.loads(PATH.read_text(encoding="utf-8"))
        for n,b in [(5,'1.2657342'),(6,'1.3213257'),(7,'1.3144299'),(8,'1.3624414')]:
            require(check(n,db[str(n)])>=F(b),'target missed')
if __name__=='__main__':main()

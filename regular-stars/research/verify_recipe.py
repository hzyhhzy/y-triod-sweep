"""Quantitative dyadic construction using the base polygon in wfold2.json.
All decisions use Python integers and rational arithmetic. See dyadic-proof.md.
"""
from fractions import Fraction as F
from pathlib import Path
from math import isqrt,ceil
import json,sys,time
import verify_wings as vw
from verify import T,require,unit,rotate
C=10**8
PAD=10*T//C
S=5*10**7
# One explicit finite specification that fits under the displayed 7-place bound.
PREVIEW=(1200000,300000,80000,20000,5000,1000,300,70,20)
def decimal(x,n=13):
    v=str(ceil(x*10**n)).zfill(n+1)
    return v[:-n]+'.'+v[-n:]
def rows(d):
    K=d['half']
    def pt(i):
        x,y,f,w=K[i]
        if i==len(K)-1:
            x,y=rotate(x,0,unit(-1,10))
        return x,y
    for j,(a,b) in enumerate(zip(K,K[1:])):
        x,y=pt(j);u,v=pt(j+1)
        dx=u-x;dy=v-y
        # Crossing the last endpoint costs at most 3 grid units per component.
        L=F(isqrt(dx**2+dy**2)+7,T)
        D=F(11*abs(b[2]-a[2]),70*T)
        M=ceil(S*(L+D))
        h=F(max(a[3],b[3]),T)
        require(h<=F(9,125),'h>0.072')
        R,I=unit(a[2]+b[2],80*T)
        tang=F(abs(dy*R-dx*I)+25*T,T*T)
        normal=tang+L*(D/2+F(3,C))
        yield (M,h,D,L,normal)

def factor(k,h,secondary=1):
    # k pivot levels on both ends. Only the compensating edges change colour.
    t=F(k-1,k+3)
    return F(4,k+3)+2*t*h/(2+t*h)*secondary
def calc_table(table,A,levels,verbose=True):
    require(levels and all(type(k)==int and 1<=k<=10000000 for k in levels),'levels')
    count=0;price=F(0);rot=F(0)
    E=1
    for k in reversed(levels):
        # 2 * (2**(k-1) + (2**(k-1)-1)*E), evaluated by bit shifts.
        E=((1+E)<<k)-2*E
    for M,h,D,L,Y in table:
        t=F(levels[0]-1,levels[0]+3)
        V=max((1+F(1,C))*D,Y/(1-t*h))
        def up(z):
            return F(ceil(z*10**20),10**20)
        Q=F(1)
        for k in levels[:0:-1]:
            s=F(k-1,k+3)*h
            Q=up(factor(k,h,Q)/(1-s))
        k=levels[0];s=t*h
        price+=up(h*h*V*factor(k,h,Q))
        rot+=up(V*(1+F(1,5)*h) if len(levels)>1 else V)
        count+=M
        # Every repeated replacement affects only the secondary mass.
        # An initial v(±1) costs at most 1/(1-h); at most h of it changes colour.
        require(F(1,1)/(1-h)*(1+F(1,5)*h)<=F(6,5),'variation coefficient')
        require(V/M<=F(23,10**9),'piece too long')
    B=A+10*price
    count*=E
    if verbose:
        strokes=40*count
        pretty=strokes if strokes.bit_length()<12000 else '< 2^'+str(strokes.bit_length())
        print('levels',levels,'cost <=',decimal(10*price,19),'total <=',decimal(B,23),'rigid strokes',pretty,'slope variation <=',decimal(40*rot,6))
    return B,40*count,40*rot
def run(path):
    start=time.perf_counter()
    d=json.loads(Path(path).read_text())
    a,n,j=vw.check(d,pad=PAD)
    A=F(a,2*T*T)
    print('certified body',decimal(A,24),'pad',PAD,'cells',n,'depth',j,flush=True)
    tab=list(rows(d))
    print('subdivisions per half-sector',sum(e[0]for e in tab))
    for levels,target in [([15],F(201,100)),([19],F(201,100)),([50,8],F(20091,10000)),([68,9],F(2009,1000)),([150,17],F(20088,10000)),(PREVIEW,F(20084920,10**7))]:
        B,N,R=calc_table(tab,A,levels)
        require(B<target,'target not reached')
    print('verified all recipes, seconds',round(time.perf_counter()-start,1))
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'proofs/wfold2.json')

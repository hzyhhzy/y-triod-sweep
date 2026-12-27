"""Random access to the full rigid, piecewise dyadic recipe of dyadic-proof.md.

The formulas over the reals define the construction; this module prints sample
poses in floating point, never used to decide the rigorous area bound.
For angles of very deep levels use --digits and install mpmath.
"""
import argparse,json,bisect,math,cmath
from pathlib import Path
from verify_recipe import rows, T
def size(seq):
    n=1
    for k in reversed(seq):
        m=1<<(k-1)
        n=2*(m+(m-1)*n)
    return n
def point(x,dp=1):return (dp,-x*dp)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def lookup(seq,h,d,index,start=(0,0),default=None):
    """(p0,q0),(p1,q1),sign. sign=-1 means a left-extended stroke."""
    if not seq:
        if default not in (-1,1) or index:raise ValueError('invalid leaf')
        return start,add(start,d),default
    k=seq[0]
    t=h*(k-1)/(k+3)
    step=h*2/(k+3)
    side=size(seq)//2
    ex=size(seq[1:])
    a=1-t
    left=(d[0]+d[1]/a)/2
    sign=-1
    dp=left
    if index>=side:
        index-=side;sign=1;dp=d[0]-left
        start=add(start,point(-a,left))
    for j in range(k-1):
        nxt=a+step
        sub=(side-ex)//2
        child=dp*(1+a)/(2*(1+nxt))
        jump=dp*step/(1+nxt)
        if index>=sub:
            start=add(start,point(sign*nxt,child));index-=sub
            if index<ex:
                return lookup(seq[1:],h,point(-sign,jump),index,start,-sign)
            index-=ex;start=add(start,point(-sign,jump))
        dp=child;a=nxt;side=sub
    if index or side!=1:raise ValueError('bad index')
    return start,add(start,point(sign*a,dp)),sign

class Recipe:
    def __init__(self,path='proofs/wfold2.json',levels=(15,),digits=0):
        self.d=json.loads(Path(path).read_text())
        self.levels=tuple(levels)
        if not levels or any(type(k)!=int or k<1 for k in levels):raise ValueError('levels')
        self.width=size(self.levels)
        self.steps=[0]
        for m,*_ in rows(self.d):
            if m<=0:raise ValueError('duplicate knot')
            self.steps.append(self.steps[-1]+m)
        self.half=self.steps[-1]*self.width
        self.count=40*self.half
        if digits:
            import mpmath as mp
            mp.mp.dps=digits
            self.pi,self.exp,self.tan,self.atan,self.f,self.z=mp.pi,mp.exp,mp.tan,mp.atan,mp.mpf,mp.mpc
        else:
            self.pi,self.exp,self.tan,self.atan,self.f,self.z=math.pi,cmath.exp,math.tan,math.atan,float,complex
        def parse(v,j):
            x,y,p,h=v
            z=self.z(x,y)/T
            if j==len(self.d['half'])-1:z*=self.exp(-1j*self.pi/5)
            return z,self.pi*p/(20*T),self.f(h)/T
        self.K=[parse(v,j)for j,v in enumerate(self.d['half'])]
    def endpoints(self,index):
        if index<0 or index>=self.count:raise IndexError(index)
        half,w=divmod(index,self.half)
        q,j=divmod(half,10)
        mirror=j%2
        if mirror:w=self.half-1-w
        l,i=divmod(w,self.width)
        k=bisect.bisect_right(self.steps,l)-1
        m=self.steps[k+1]-self.steps[k]
        r=self.f(l-self.steps[k])/m
        (A,a,h),(B,b,g)=self.K[k:k+2]
        dc=(B-A)/m;da=(b-a)/m
        z=A+(B-A)*r;t=a+(b-a)*r;h=h+(g-h)*r
        u=self.exp(1j*t)
        p=self.tan(da)
        v=dc/u
        d=(p,v.imag-p*v.real)
        lo,hi,s=lookup(self.levels,h,d,i)
        return (q,(j+1)//2,mirror),z,t,u,h*s,lo,hi
    def frame(self,j,z,t):
        q,r,mir=j
        if mir:z=z.conjugate();t=-t
        return z*self.exp(-2j*self.pi*r/5),t+self.pi*r/10+self.pi*q/2
    def stroke(self,index,f):
        if not 0<=f<=1:raise ValueError('fraction')
        j,z,t,u,x,a,b=self.endpoints(index)
        if j[2]:f=1-f
        p=a[0]+(b[0]-a[0])*f
        q=a[1]+(b[1]-a[1])*f
        return self.frame(j,z+u*self.z(x,q+p*x),t+self.atan(p))
    def node(self,half,after):
        k=half%10;mir=k%2
        z,t,h=self.K[-1 if bool(mir)^bool(after) else 0]
        return self.frame((half//10,(k+1)//2,mir),z,t)
    def slide(self,index,f):
        """Connection immediately preceding stroke index. Index=count is the final slide.
        At a half-sector boundary two straight slides meet at the designated physical centre.
        """
        if not 0<=index<=self.count or not 0<=f<=1:raise ValueError('slide')
        if index==0:P=self.node(0,False)
        else:P=self.stroke(index-1,1)
        if index==self.count:Q=self.node(39,True)
        else:Q=self.stroke(index,0)
        if index and index!=self.count and index%self.half==0:
            C=self.node(index//self.half,False)
            if f<=.5:Q=C;f=2*f
            else:P=C;f=2*f-1
        return P[0]+(Q[0]-P[0])*f,P[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--cert',default='proofs/wfold2.json')
    p.add_argument('--levels',nargs='+',type=int,default=[15])
    p.add_argument('--digits',type=int,default=0)
    p.add_argument('--part',choices=['stroke','slide'],default='stroke')
    p.add_argument('--index',type=int,nargs='+')
    p.add_argument('--fraction',default='0.5')
    a=p.parse_args()
    r=Recipe(a.cert,a.levels,a.digits)
    f=r.f(a.fraction)
    print('turning strokes',r.count)
    for j in a.index or [0,1,r.width-1,r.half-1,r.half,r.count-1]:
        z,t=getattr(r,a.part)(j,f)
        print(a.part,j,'x',z.real,'y',z.imag,'angle radians',t)
if __name__=='__main__':main()

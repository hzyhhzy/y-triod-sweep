"""Standalone proof checker for a continuously rotating union of unit spokes.

Run 'python verify.py proofs/b3.json'. Standard library only. No floats,
trigonometry library, geometric packages or machine-specific integer limits.
The JSON polygon is untrusted. All decisive tests below use integer arithmetic.
"""
import json,sys,time
from fractions import Fraction
from pathlib import Path

T=10**15                  # coordinate and fraction scale in certificates
B=10**40                  # internal precision in the trigonometric routine
def require(claim,text):
    if not claim:raise ValueError(text)
def pi_integer():
    # Machin identity with consecutive partial sums as strict enclosures.
    def atan(k):
        s=sum(Fraction((-1)**i,(2*i+1)*k**(2*i+1)) for i in range(36))
        return s,s+Fraction(1,73*k**73)
    a,b=atan(5);c,d=atan(239)
    x,y=(16*a-4*d)*B,(16*b-4*c)*B
    require(x//1==y//1,'pi enclosure failed')
    return x//1
PI=pi_integer()
def unit(p,q):
    """T times exp(2pi i p/q), component error less than 2 grid units."""
    j=(8*p+q)//(2*q)
    x=((4*p-j*q)*PI)//(2*q)
    # |x|/B <= pi/4, argument error < 2/B.
    term=c=B;s=0
    for k in range(1,41):
        term=term*x//(B*k)
        if k&1:s+=-term if k&2 else term
        else:c+=-term if k&2 else term
    c,s=c*T//B,s*T//B
    return ((c,s),(-s,c),(-c,-s),(s,-c))[j%4]

def rotate(x,y,u):
    return ((x*u[0]-y*u[1])//T,(x*u[1]+y*u[0])//T)
def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def bbox(a,b):
    return min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])
def overlap(k,l):
    return k[0]<=l[2] and l[0]<=k[2] and k[1]<=l[3] and l[1]<=k[3]
def meet(a,b,c,d):
    # Caller already tested closed boxes.
    return orient(a,b,c)*orient(a,b,d)<=0 and orient(c,d,a)*orient(c,d,b)<=0

class Node:
    __slots__='x','y','u','v','box','leaf','left','right'
    def __init__(self,edges):
        self.x=min(e[2][0] for e in edges)
        self.y=min(e[2][1] for e in edges)
        self.u=max(e[2][2] for e in edges)
        self.v=max(e[2][3] for e in edges)
        self.box=(self.x,self.y,self.u,self.v)
        if len(edges)<=6:
            self.leaf=edges
        else:
            self.leaf=None
            k=int(self.u-self.x<self.v-self.y)
            edges.sort(key=lambda e:e[0][k]+e[1][k])
            m=len(edges)//2
            self.left=Node(edges[:m]);self.right=Node(edges[m:])
    def query(self,box):
        if not overlap(self.box,box):return
        if self.leaf is None:
            yield from self.left.query(box);yield from self.right.query(box)
        else:
            for e in self.leaf:
                if overlap(e[2],box):yield e

def polygon(poly,point):
    """Check a simple, counterclockwise polygon and a strictly interior point."""
    n=len(poly)
    require(n>=3 and len(set(poly))==n,'repeated vertex or invalid size')
    edges=[(p,poly[(i+1)%n],bbox(p,poly[(i+1)%n]),i) for i,p in enumerate(poly)]
    root=Node(edges.copy())
    twice=w=0
    for a,b,box,i in edges:
        twice+=a[0]*b[1]-a[1]*b[0]
        c=poly[i-1]
        if orient(c,a,b)==0:
            require((a[0]-c[0])*(b[0]-a[0])+(a[1]-c[1])*(b[1]-a[1])>0,'folded edge')
        for p,q,_,j in root.query(box):
            if i+1<j and j-i<n-1:
                require(not meet(a,b,p,q),f'intersection of edges {i} and {j}')
        k=orient(a,b,point)
        require(k!=0 or not overlap(box,(*point,*point)),'initial centre on boundary')
        if a[1]<=point[1]<b[1] and k>0:w+=1
        if b[1]<=point[1]<a[1] and k<0:w-=1
    require(w==1 and twice>0,'wrong orientation or initial centre outside')
    return root,twice

def clear(root,P,rad):
    """Find strict separating axes for the expanded hull of P and all edges."""
    X=min(p[0] for p in P)-rad
    Y=min(p[1] for p in P)-rad
    U=max(p[0] for p in P)+rad
    V=max(p[1] for p in P)+rad
    if root.x>U or root.u<X or root.v<Y or root.y>V:return True
    axes=[]
    for i,j in ((0,1),(2,3),(1,3),(0,2),(1,2),(0,3)):
        a,b=P[i],P[j]
        nx=b[1]-a[1];ny=a[0]-b[0]
        v=[nx*x+ny*y for x,y in P]
        pad=(abs(nx)+abs(ny))*rad
        axes.append((nx,ny,min(v)-pad,max(v)+pad))
    stack=[root]
    while stack:
        v=stack.pop()
        if v.x>U or v.u<X or v.v<Y or v.y>V:continue
        for nx,ny,lo,hi in axes[:2]:
            x0,x1=(v.x,v.u) if nx>=0 else (v.u,v.x)
            y0,y1=(v.y,v.v) if ny>=0 else (v.v,v.y)
            if nx*x0+ny*y0>hi or nx*x1+ny*y1<lo:break
        else:
            if v.leaf is None:
                stack.append(v.left);stack.append(v.right)
                continue
            for a,b,z,i in v.leaf:
                if z[0]>U or z[2]<X or z[1]>V or z[3]<Y:continue
                for nx,ny,lo,hi in axes:
                    u=nx*a[0]+ny*a[1];w=nx*b[0]+ny*b[1]
                    if (u>hi and w>hi) or (u<lo and w<lo):break
                else:
                    nx=b[1]-a[1];ny=a[0]-b[0]
                    val=nx*a[0]+ny*a[1]
                    pad=rad*(abs(nx)+abs(ny))
                    if all(nx*x+ny*y>val+pad for x,y in P):continue
                    if all(nx*x+ny*y<val-pad for x,y in P):continue
                    return False
    return True

def test(root,p,q,rad):
    a,b=p;c,d=q
    if clear(root,(a,b,c,d),rad):return True
    # Optional radial split, arbitrary 0 < k/T < 1 is valid. If the two
    # endpoint segments cross, this choice reduces the waste near a fold.
    ca,cb=orient(c,d,a),orient(c,d,b)
    ac,ad=orient(a,b,c),orient(a,b,d)
    if ca==cb or ac==ad:return False
    k=(ca*T//(ca-cb)+ac*T//(ac-ad))//2
    if not 0<k<T:return False
    e=((a[0]*(T-k)+b[0]*k)//T,(a[1]*(T-k)+b[1]*k)//T)
    f=((c[0]*(T-k)+d[0]*k)//T,(c[1]*(T-k)+d[1]*k)//T)
    return clear(root,(a,e,c,f),rad+1) and clear(root,(e,b,f,d),rad+1)

def check(cert,verbose=False):
    n=cert['n'];s=n+1
    require(type(n)==int and 3<=n<=10000 and cert['scale']==T,'bad dimension/scale')
    knots=[tuple(row) for row in cert['knots']]
    require(len(knots)>0 and knots[0][2]==0,'incorrect initial angle')
    for x,y,f in knots:
        require(all(type(v)==int and abs(v)<=5*T for v in (x,y,f)) and abs(x)<=T and abs(y)<=T,'invalid knot')
    poly=[tuple(t) for t in cert['polygon']]
    for x,y in poly:
        require(type(x)==int and type(y)==int,'noninteger polygon')
    root,twice=polygon(poly,knots[0][:2])
    if verbose:print('polygon OK',len(poly),'vertices',flush=True)
    leaves=0;depth=0
    for j in range(s):
        w=unit(-j,s);v=unit(-j-1,s)
        rows=[(*rotate(x,y,w),f) for x,y,f in knots]
        rows.append((*rotate(*knots[0][:2],v),T))
        for ind,((x,y,f),(X,Y,F)) in enumerate(zip(rows,rows[1:])):
            for k in range(n):
                arg0=(k*s-j*n)*T+f
                def pose(a,b):
                    # Exact time fraction a/b inside one linear interval.
                    c=((x*(b-a)+X*a)//b,(y*(b-a)+Y*a)//b)
                    dx,dy=unit(arg0*b+(F-f)*a,b*n*s*T)
                    return c,(c[0]+dx,c[1]+dy)
                def verify(l,b,p,q):
                    nonlocal leaves,depth
                    # Linear-interpolation error <= |angle span|^2 / 8.
                    den=T*(n*s*b)**2
                    rad=10+(5*(F-f)**2+den-1)//den
                    if test(root,p,q,rad):
                        leaves+=1;depth=max(depth,b.bit_length()-1)
                        return
                    if b>=2**30:
                        raise ValueError(f'cannot prove clearance: sector {j}, interval {ind}, arm {k}, t={l}/{b}, {p}, {q}')
                    mid=pose(2*l+1,2*b)
                    verify(2*l,2*b,p,mid);verify(2*l+1,2*b,mid,q)
                verify(0,1,pose(0,1),pose(1,1))
        if verbose:print('sector',j+1,'of',s,'OK',leaves,'cells so far',flush=True)
    return twice,leaves,depth

def report(cert,verbose=False):
    begin=time.monotonic()
    twice,cells,depth=check(cert,verbose)
    divisor=2*T*T
    digits=str(twice*10**31//divisor).zfill(32)
    print(f"n={cert['n']} certified upper polygon area = {digits[:-31]}.{digits[-31:]}, "
          f"{cells} cells, max depth {depth}, {time.monotonic()-begin:.2f}s",flush=True)
    return dict(n=cert['n'],numerator=twice,denominator=divisor,cells=cells,depth=depth)
if __name__=='__main__':
    for f in sys.argv[1:]:
        report(json.loads(Path(f).read_text(encoding='utf-8')),True)

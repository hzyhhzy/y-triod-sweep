"""Certified upper area of an integer simple polygon plus overlapping convex caps.
Python standard library. No length, angle, or winding decision in floating point.
"""
from verify_tips import *
from fractions import Fraction as F

def point_box(p):
    return min(x for x,y in p),min(y for x,y in p),max(x for x,y in p),max(y for x,y in p)
def edges(p):
    return zip(p,p[1:]+p[:1])
def restrict(a,b,Q,tie):
    """Segment a->b parameter range in a CCW convex polygon.
    Keep the earlier polygon's copy of each coincident oriented boundary.
    Opposite coincident orientations cancel.
    """
    x,y=a;X,Y=b
    l=0;m=1;r=1;n=1
    for p,q in edges(Q):
        u,v=p;s=q[0]-u;t=q[1]-v
        A=s*(y-v)-t*(x-u)
        B=s*(Y-v)-t*(X-u)
        if A<0:
            if B<=0:return None
            if -A*m>l*(B-A):l,m=-A,B-A
        elif B<0:
            if not A:return None
            if A*n<r*(A-B):r,n=A,A-B
        elif not A and not B and tie and (X-x)*s+(Y-y)*t>0:
            return None
        if l*n>=m*r:return None
    return F(l,m),F(r,n)

def in_body(a,b,root):
    """Union of closed intervals of an oriented segment in the base polygon.
    The base outranks all other coincident edges.
    """
    x,y=a;dx=b[0]-x;dy=b[1]-y;dd=dx*dx+dy*dy
    stack=[root];wind=0;events=[];cover=[]
    while stack:
        nd=stack.pop()
        l=nd.x-x;h=nd.u-x;v=nd.y-y;w=nd.v-y
        if dx*(l if dx>0 else h)+dy*(v if dy>0 else w)>dd:continue
        if dx*(v if dx>0 else w)>dy*(h if dy>0 else l):continue
        if dx*(w if dx>0 else v)<dy*(l if dy>0 else h):continue
        if nd.leaf is None:
            stack.extend((nd.left,nd.right))
            continue
        for (i,j),(p,q),box,k in nd.leaf:
            i-=x;j-=y;p-=x;q-=y
            s=dx*j-dy*i;t=dx*q-dy*p
            if s==0 and t==0:
                L=dx*i+dy*j;R=dx*p+dy*q
                if L>R:L,R=R,L
                if R>0 and L<dd:cover.append((F(max(0,L),dd),F(min(dd,R),dd)))
                continue
            if (s>0)==(t>0):continue
            num=i*q-j*p;den=t-s
            dw=-1 if den>0 else 1
            if den<0:num=-num;den=-den
            if num<=0:wind+=dw
            elif num<den:events.append((F(num,den),dw))
    last=0
    for pos,dw in sorted(events):
        if wind and pos>last:cover.append((last,pos))
        wind+=dw
        last=pos
    if wind:cover.append((last,1))
    return cover

def contribution(a,b,ranges,excess):
    """Upper-round each signed Green integral in units of twice the area
    of one integer grid square. For a body edge, subtract its hidden part.
    """
    z=a[0]*b[1]-a[1]*b[0]
    if not ranges:return 0 if excess else z
    if not z:return 0
    result=0 if excess else z
    last=0
    for l,r in sorted(ranges):
        if l>=1 or last>=1:break
        if l<last:l=last
        if r<=l:continue
        f=r-l
        result-=(z*f.numerator)//f.denominator
        last=r
    return result

def neighbors(allQ,bs,tree,threshold=0):
    """Exact broad-phase separation for convex caps."""
    groups=[[] for _ in allQ]
    axes=[]
    for pts in allQ:
        a,b=max(edges(pts),key=lambda t:(t[1][0]-t[0][0])**2+(t[1][1]-t[0][1])**2)
        u=b[1]-a[1];v=a[0]-b[0]
        vals=[u*x+v*y for x,y in pts]
        axes.append((u,v,min(vals),max(vals)))
    def sep(t,pts):
        u,v,l,r=t
        low=True;high=True
        for x,y in pts:
            z=u*x+v*y
            if z>=l:low=False
            if z<=r:high=False
            if not low and not high:return False
        return True
    for i,Q in enumerate(allQ):
        for _,_,box,j in tree.query(bs[i]):
            if i>=j:continue
            if sep(axes[i],allQ[j]) or sep(axes[j],Q):continue
            groups[i].append(j);groups[j].append(i)
    return groups

def merge(P,chips,verbose=False,prepared=None):
    """Returns an integer upper bound for 2*(area(P union chips)-area(P))."""
    if not chips:return 0
    t=time.perf_counter()
    if prepared is None:
        root=Node([(a,b,bbox(a,b),i)for i,(a,b) in enumerate(edges(P))])
    else:root=prepared
    allQ=[list(map(tuple,H)) for H in chips]
    bs=[point_box(Q) for Q in allQ]
    tree=Node([(H[0],H[-1],bs[i],i)for i,H in enumerate(allQ)])
    pairs=neighbors(allQ,bs,tree)
    if verbose:print('neighbors',sum(map(len,pairs)),round(time.perf_counter()-t,2),flush=True)
    delta=0
    for a,b in edges(P):
        cov=[]
        for _,_,_,j in tree.query(bbox(a,b)):
            r=restrict(a,b,allQ[j],True)
            if r:cov.append(r)
        delta+=contribution(a,b,cov,True)
    if verbose:print('main complete',round(time.perf_counter()-t,2),flush=True)
    for i,Q in enumerate(allQ):
        for a,b in edges(Q):
            cov=[]
            box=bbox(a,b)
            hide=False
            for j in pairs[i]:
                if not overlap(bs[j],box):continue
                r=restrict(a,b,allQ[j],i<j)
                if not r:continue
                if r==(0,1):
                    hide=True;break
                cov.append(r)
            if hide:continue
            cov+=in_body(a,b,root)
            delta+=contribution(a,b,cov,False)
        if verbose and i%2000==1999:print('caps',i+1,round(time.perf_counter()-t,2),flush=True)
    require(delta>=0,'negative excess area')
    return delta
if __name__=='__main__':
    for dest in sys.argv[1:]:
        d=json.loads(Path(dest).read_text())
        path=Path('proofs')/('body'+Path(dest).stem[-1]+'.json')
        P=[tuple(row)for row in json.loads(path.read_text())['polygon']]
        t=time.perf_counter()
        a=merge(P,[h for k,j,h in d['pieces']],True)
        z=d['base']+(a+d['err'])*10
        print('provisional',dest,'one half',a/2e30,'x10+base',z/2e30,'sec',time.perf_counter()-t)

"""A certificate with a shared main polygon and a finite list of excess sheets.
With presplit=False, charge each of the ten copies separately. The final
checker verify_finite.py also removes overlaps between the larger sheets
within each copy and the common polygon. presplit=True is a heuristic only.
"""
from verify import *
def hull(points):
    pts=sorted(set(points))
    def chain(points):
        q=[]
        for p in points:
            while len(q)>=2 and orient(q[-2],q[-1],p)<=0:q.pop()
            q.append(p)
        return q
    return chain(pts)[:-1]+chain(pts[::-1])[:-1]
def area2(vertices):
    if len(vertices)<3:return 0
    return sum(x*v-y*u for (x,y),(u,v) in zip(vertices,vertices[1:]+vertices[:1]))
def enclose(p,q,rad):
    return hull([(x+a,y+b)for x,y in (p+q) for a in (-rad,rad) for b in (-rad,rad)])
def cost(p,q,rad):
    vs=hull(p+q)
    # exact area of Minkowski sum of hull and axis-aligned square
    w=max(x for x,y in p+q)-min(x for x,y in p+q)
    h=max(y for x,y in p+q)-min(y for x,y in p+q)
    return area2(vs)+4*rad*(w+h+2*rad)
def split(p,q,num,den):
    def pt(a,b):
        return ((a[0]*(den-num)+b[0]*num)//den,(a[1]*(den-num)+b[1]*num)//den)
    a,b=p;c,d=q
    return pt(a,b),pt(c,d)
def step_cost(p,q,r):
    a,b=p;c,d=q
    ca,cb=orient(c,d,a),orient(c,d,b)
    ac,ad=orient(a,b,c),orient(a,b,d)
    result=cost(p,q,r)
    if ca==cb or ac==ad:return result
    k=(ca*T//(ca-cb)+ac*T//(ac-ad))//2
    if not 0<k<T:return result
    e,f=split(p,q,k,T)
    return min(result,cost((a,e),(c,f),r+1)+cost((e,b),(f,d),r+1))
def check(d,verbose=False,presplit=False,emit=None,thin=1500000,part=None):
    require(d['scale']==T and d['kind']=='tip-cross-v1','format')
    K=[tuple(row) for row in d['half']]
    require(len(K)>1 and K[0][1:]==(0,0) and K[-1][1:]==(0,T),'endpoints')
    for p in K:
        require(len(p)==3 and all(type(x)==int and abs(x)<=T for x in p),'range')
    P=[tuple(row) for row in d['polygon']]
    require(all(type(x)==int and type(y)==int for x,y in P),'polygon')
    root,twice=polygon(P,K[0][:2])
    if verbose:print('polygon OK',len(P),flush=True)
    leaves=0;depth=0;outer=0;tested=0;cache={}
    def radius(k):
        x,y,f=K[k]
        return (x,y) if k<len(K)-1 else rotate(x,0,unit(-1,10))
    def sections(g,distno):
        nonlocal leaves,depth,outer,tested
        rot=unit(-g,5)
        sign=1 if not distno else -1
        def pose0(i):
            x,y=radius(i)
            return *rotate(x,y*sign,rot),sign*K[i][2]
        knots=[pose0(i) for i in range(len(K))]
        w=0
        pos=knots[0][:2]
        for l,h in zip(P,P[1:]+P[:1]):
            side=orient(l,h,pos)
            if l[1]<=pos[1]<h[1] and side>0:w+=1
            if h[1]<=pos[1]<l[1] and side<0:w-=1
        require(w==1 and clear(root,[pos]*4,30),'start inside')
        for i,((x,y,f),(X,Y,F)) in enumerate(zip(knots,knots[1:])):
            df=F-f
            def frame(a,b):
                cx=(x*(b-a)+X*a)//b;cy=(y*(b-a)+Y*a)//b
                u,v=unit((f-8*g*T)*b+df*a,40*T*b)
                return (cx,cy),(cx+u,cy+v),(cx-v,cy+u),(cx-u,cy-v),(cx+v,cy-u)
            def testpiece(l,b,p,q,arms):
                nonlocal leaves,depth,outer,tested
                rad=24+(5*df*df+T*(40*b)**2-1)//(T*(40*b)**2)
                tiny=rad<=thin
                todo=[]
                for k in arms:
                    U=(p[0],p[k]);V=(q[0],q[k])
                    if test(root,U,V,rad):
                        leaves+=1
                        continue
                    if not tiny:
                        todo.append(k);continue
                    # Charge excess beyond a guaranteed contained prefix.
                    # For nearly fixed-axis slides the full arm costs almost zero.
                    tested+=1
                    total=step_cost(U,V,rad)
                    sub=None
                    if total>10**19:
                        l0,h0=0,1024
                        while l0+1<h0:
                            med=(l0+h0)//2
                            e,f0=split(U,V,med,1024)
                            if test(root,(p[0],e),(q[0],f0),rad+1):l0=med
                            else:h0=med
                        if l0:
                            e,f0=split(U,V,l0,1024)
                            cost2=step_cost((e,p[k]),(f0,q[k]),rad+1)
                            if cost2<total:
                                total=cost2
                                sub=((e,p[k]),(f0,q[k]),rad+1)
                    if emit is not None:
                        emit(k,i,total,*(sub if sub else (U,V,rad)))
                    outer+=total;leaves+=1
                if todo:
                    B=2*b
                    M=frame(l*2+1,B)
                    depth=max(depth,b.bit_length())
                    testpiece(2*l,B,p,M,todo)
                    testpiece(2*l+1,B,M,q,todo)
            # The centre need not stay in the polygon to make the cost valid
            # if the whole arm is charged. Here require its sweep to be inside.
            C=frame(0,1);D=frame(1,1)
            require(clear(root,(C[0],C[0],D[0],D[0]),22),'centre')
            testpiece(0,1,C,D,(1,2,3,4))
            if verbose and i%1000==999:print('sector',g,sign,'piece',i+1,outer/(2*T*T),flush=True)
        if verbose:print('checked',g,sign,'status',leaves,outer/(2*T*T),flush=True)
    if part is not None:
        require(type(part)==int and 0<=part<10,'part number')
        sections(part//2,part%2)
        return twice+outer,twice,leaves,depth,tested
    if presplit:
        sections(0,0)
        return twice+10*outer,twice,leaves,depth,tested
    for g in range(5):
        for distno in range(2):sections(g,distno)
    return twice+outer,twice,leaves,depth,tested
def report(d,verbose=False):
    start=time.perf_counter()
    a,b,c,e,k=check(d,verbose)
    fmt=lambda x:str(x*5).zfill(32)
    z=fmt(a)
    print('verified bound',z[:-31]+'.'+z[-31:],'outside',fmt(a-b),'units of 1e-31','cells',c,'maxDepth',e,'charged',k,'sec',round(time.perf_counter()-start,1),flush=True)
    return a
if __name__=='__main__':
    for arg in sys.argv[1:]:
        report(json.loads(Path(arg).read_text()),True)

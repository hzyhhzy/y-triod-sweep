"""Check an integer polygon covering a continuous family of rectangles and spines.
Depends only on the integer predicates and trigonometry in verify.py.
See relax.md for why this is an upper bound for the infimum for actual crosses.
"""
import json,sys,time
from pathlib import Path
from verify import T,unit,rotate,polygon,require,test

def check(d,verbose=False,pad=0):
    require(type(pad)==int and pad>=0,'bad clearance')
    require(d['scale']==T and d['model']=='cross-strip-D5-v1','format')
    K=[tuple(v) for v in d['half']]
    require(len(K)>1,'missing path')
    for x,y,f,w in K:
        require(all(type(q)==int and abs(q)<=T for q in (x,y,f,w)),'range')
        require(0<=2*w<=T,'width: the spine must meet both side edges')
    require(K[0][1]==K[0][2]==0 and K[-1][1]==0 and K[-1][2]==T,'end poses')
    # Last centre encoded by its signed distance along the ray of angle -pi/5.
    poly=[tuple(p) for p in d['polygon']]
    require(all(type(u)==int and type(v)==int for u,v in poly),'coordinates')
    root,twice=polygon(poly,K[0][:2])
    if verbose: print('simple polygon',len(poly),flush=True)
    count=0;depth=0
    for j in range(5):
        for sign in (1,-1):
            phase=unit(-j,5)
            knots=[(*rotate(x,y*sign,phase),sign*f,w) for x,y,f,w in K[:-1]]
            knots.append((*rotate(K[-1][0],0,unit(-2*j-sign,10)),sign*T,K[-1][-1]))
            for no,(P,Q) in enumerate(zip(knots,knots[1:])):
                x,y,f,w=P;X,Y,F,W=Q
                def pose(l,b):
                    nonlocal j
                    xx=(x*(b-l)+X*l)//b
                    yy=(y*(b-l)+Y*l)//b
                    width=(w*(b-l)+W*l)//b
                    r,s=unit((f-8*j*T)*b+(F-f)*l,40*T*b)
                    def point(h,k):
                        return (xx+(r*h-s*k)//T,yy+(s*h+r*k)//T)
                    return (point(width,T),point(-width,T),point(-width,-T),point(width,-T),
                            point(width-T,0),point(T-width,0))
                def recur(l,b,U,V,edges):
                    nonlocal count,depth
                    # theta increment at most |df|/(6*T*b), corner norm at most 2.
                    # second derivative on a cell at most 2*alpha**2+2*alpha*abs(dw)/T/b.
                    # divide this by 8 and convert to integer coordinate units.
                    num=(F-f)**2+6*abs((F-f)*(W-w))
                    den=144*T*b*b
                    rad=18+pad+(num+den-1)//den
                    todo=[]
                    for i,k in edges:
                        if test(root,(U[i],U[k]),(V[i],V[k]),rad):
                            count+=1;depth=max(depth,b.bit_length()-1)
                        else:todo.append((i,k))
                    if not todo:return
                    require(b<2**29,f'clearance {j} {sign} interval {no} cell {l}/{b}, {todo} {U}')
                    M=pose(2*l+1,2*b)
                    recur(2*l,2*b,U,M,todo)
                    recur(2*l+1,2*b,M,V,todo)
                recur(0,1,pose(0,1),pose(1,1),((0,1),(1,2),(2,3),(3,0),(4,5)))
            # Check a single centre as a seed in the interior for every copy.
            a,b=knots[0][:2]
            wind=0
            for (p,q),(r,s) in zip(poly,poly[1:]+poly[:1]):
                det=(r-p)*(b-q)-(s-q)*(a-p)
                if q<=b<s and det>0:wind+=1
                if s<=b<q and det<0:wind-=1
                require(det or not (min(p,r)<=a<=max(p,r) and min(q,s)<=b<=max(q,s)),'seed touches edge')
            require(wind==1 and test(root,((a,b),(a,b)),((a,b),(a,b)),15),'outside seed')
            if verbose:print('checked',j,sign,count,flush=True)
    return twice,count,depth
def report(d,verbose=False):
    start=time.perf_counter()
    a,c,h=check(d,verbose)
    m=str(a*5).zfill(32)
    print('verified area',m[:-31]+'.'+m[-31:],'cells',c,'maxDepth',h,'sec',round(time.perf_counter()-start,1),flush=True)
    return a
if __name__=='__main__':
    for p in sys.argv[1:]:
        report(json.loads(Path(p).read_text()),True)

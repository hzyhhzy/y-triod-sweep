"""Optional SLSQP refinement of the retained sliding-strip trajectory."""
from relax import *
import ctypes as ct
import os
from threadpoolctl import threadpool_limits
from scipy.optimize import minimize
HERE=Path(__file__).resolve().parent
W=ct.CDLL(str(Path(__file__).resolve().parent/'build'/('wings.dll' if os.name=='nt' else 'wings.so')))
W.wings.argtypes=[ct.c_int]*4+[ct.c_void_p]*3
W.wings.restype=ct.c_double
def calc(X,q=3,robust=False):
    X=np.ascontiguousarray(X);z=np.zeros_like(X);info=np.zeros(8)
    def call(Y):
        return W.wings(len(X)-1,q,5,0,Y.ctypes.data,z.ctypes.data,info.ctypes.data)
    a=call(X)
    if robust and (abs(info[2])>3.e-8 or not 1.<a<4.):
        for k in range(5):
            Y=X+np.random.default_rng(k+8321).normal(size=X.shape)*8.e-11*5**k
            Y[[0,-1],2]=X[[0,-1],2];Y[0,1]=0;Y[-1,:2]=(Y[-1,:2]@R(-np.pi/5)[:,0])*R(-np.pi/5)[:,0]
            Y[:,3]=np.maximum(1.e-10,Y[:,3])
            a=call(Y)
            if abs(info[2])<3.e-8 and 1.<a<4.:break
        else:a=5.
    return a,z,info
def optimize(Z,q=3,steps=300,sc=.2,rich=False,mode=0,monotone=False,flat=False,weight=1.,minwidth=1e-8,lim=.245):
    t0=time.perf_counter()
    X=Z.copy();r=R(-np.pi/5)[:,0]
    X[-1,0]=np.linalg.norm(X[-1,:2])
    X[:,3]=np.clip(X[:,3],minwidth,lim)
    weightmat=np.zeros_like(X)+sc
    weightmat[:,3]*=weight
    weightmat[:,2]*=.79
    weightmat[0,1:3]=0.
    weightmat[-1,1:3]=0.
    if flat:
        X[-1,3]=0.;weightmat[-1,3]=0.
    mask=weightmat>0.
    lo=-np.ones_like(X)*.16;hi=-lo
    lo[:,3]=minwidth-X[:,3];hi[:,3]=lim-X[:,3]
    lo=lo[mask]/weightmat[mask];hi=hi[mask]/weightmat[mask]
    x=np.zeros_like(lo)
    calls=0;best=1e30;Ybest=Z.copy()
    def fg(x):
        nonlocal calls,best,Ybest
        Y=X.copy();Y[mask]+=weightmat[mask]*x;Y[-1,:2]=r*Y[-1,0]
        a,G,I=calc(Y,q,True)
        if rich:
            a0,G0,I0=calc(Y,q//2,True)
            if a0<4:a=(4*a-a0)/3;G=(4*G-G0)/3
        if monotone and (h:=np.diff(Y[:,2])).min()<0:
            g=np.minimum(h,0.)
            a+=2.e4*(g@g)
            G[:-1,2]-=4.e4*g;G[1:,2]+=4.e4*g
        if a<best:best=a;Ybest=Y.copy()
        calls+=1;G[-1,0]=G[-1,:2]@r
        return a,G[mask]*weightmat[mask]
    res=minimize(fg,x,method='SLSQP',jac=True,options=dict(ftol=2.e-13,maxiter=steps),bounds=list(zip(lo,hi)))
    sec=time.perf_counter()-t0
    return Ybest,dict(train=best,objective_q=q,calls=calls,seconds=sec,message=str(res.message))
def savew(p,X,log):
    p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
    v=[calc(X,q,True)[0] for q in [10,20,40]]
    a=(4*v[-1]-v[-2])/3
    d=dict(kind='relaxed strip',n_arms=4,symmetry_order=5,half=X.tolist(),area_estimate=a,tests=v,search=log)
    p.write_text(json.dumps(d,indent=1))
    return a
def loadw(p):
    return np.array(json.loads(Path(p).read_text())['half'])
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output',type=Path)
    ap.add_argument('--base',type=Path,default=HERE/'seeds/wings/w0600.json')
    ap.add_argument('--q',type=int,nargs='+',default=[8,16])
    ap.add_argument('--it',type=int,default=300)
    ap.add_argument('--rich',action='store_true')
    a=ap.parse_args()
    if a.output.exists() or min(a.q)<2 or a.it<1:
        ap.error('choose a fresh output file, q >= 2 and it >= 1')
    X=loadw(a.base)
    log=[]
    with threadpool_limits(1):
        for q in a.q:
            X,info=optimize(X,q,steps=a.it,rich=a.rich)
            log.append(info)
            print(q,savew(a.output,X,log),info['message'],flush=True)

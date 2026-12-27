"""Local branch search using a vector area gradient and nonmonotone lifted angles."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from oracle import *
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits

def resamp(n,s,r,X,m,t=None):
    if t is None:t=np.arange(m)*len(X)/m
    old=close(n,s,r,X)
    return np.stack([np.interp(t,np.arange(len(old)),v) for v in old.T],axis=1)

def reflect(n,s,r,X):
    m=len(X)
    assert m%2==0
    b=2*np.pi/(n*s)
    a=np.arange(m)[::-1][:-1]
    Y=X.copy()
    Y[1:,:2]=X[a,:2]@np.diag([1,-1])@R(r).T
    Y[1:,2]=b-X[a,2]
    Y[0,1]=-X[0,1];Y[0,2]=-X[0,2]
    return Y

def space(n,s,r,X,pair=True,scale=1.,order=0.0):
    m=len(X)
    D=3*m
    if pair:
        assert m%2==0
        Y=.5*(X+reflect(n,s,r,X))
        cols=[]
        for i in range(m//2+1):
            if i in (0,m//2):
                v=np.zeros_like(Y)
                v[i,:2]=R(r*i/m)[:,0]
                cols.append(v.ravel())
                continue
            for k in range(3):
                v=np.zeros_like(Y);v[i,k]=1
                v[-i,:2]=R(r)@(v[i,:2]*[1,-1])
                v[-i,2]=-v[i,2]
                cols.append(v.ravel()/np.sqrt(2))
        B=np.stack(cols,axis=1)
    else:
        Y=X.copy();Y[0,2]=0.
        B=np.delete(np.eye(D),2,axis=1)
    if order:
        Z=B.reshape(m,3,-1)
        V=np.roll(Z,-1,axis=0)-Z
        V[-1,:2]+= (R(r)-np.eye(2))@Z[0,:2]
        K=V.reshape(D,-1)
        d,Q=np.linalg.eigh(K.T@K)
        B=B@((Q*(.01+np.abs(d))**(-order*.5))@Q.T)
    B[2::3]*=scale
    return Y,B

def search(n,s,r,Y,B,q,it=500,method='L-BFGS-B',report=None,mode=3,ftol=1e-14,
           rich=False,seed=0,noise=0.,verbose=False,inner=None):
    calls=0;best=np.inf;Xbest=Y.copy();t0=time.perf_counter();tprint=t0
    def fg(v):
        nonlocal calls,best,Xbest,tprint
        calls+=1
        X=Y+(B@v).reshape(Y.shape)
        if inner is not None:X,proj=inner(X)
        A,G,info=area(n,s,r,X,q,mode=mode)
        if rich and q>=2:
            A0,G0,inf0=area(n,s,r,X,q//2,mode=mode)
            A=(4*A-A0)/3;G=(4*G-G0)/3
        if inner is not None:G=proj(G)
        vgrad=B.T@G.ravel()
        if A<best:
            best=A;Xbest=X.copy()
        if verbose and time.perf_counter()-tprint>45:
            tprint=time.perf_counter(); print('fg',q,calls,best,A,np.linalg.norm(vgrad),flush=True)
        return A,vgrad
    rg=np.random.default_rng(seed)
    x=rg.normal(size=B.shape[1])*noise
    opts=dict(ftol=ftol,maxiter=it)
    if method=='L-BFGS-B':opts.update(maxcor=min(B.shape[1],60),maxls=25,gtol=1e-10)
    result=minimize(fg,x,method=method,jac=True,options=opts,bounds=[(-.24,.24)]*len(x) if method in ('SLSQP','L-BFGS-B') else None)
    elapsed=time.perf_counter()-t0
    if report is not None:
        report.update(objective=best,calls=calls,iterations=int(result.nit),seconds=elapsed,message=str(result.message),q=q,rich=rich,approx_motion_backward=float(-np.minimum(np.diff(np.r_[Xbest[:,2],2*np.pi/(n*s)]),0).sum()*s*180/np.pi))
    return Xbest

def evolve(n,s,r,X,tag,rounds,pair=True,mode=3,echo=True):
    start=time.perf_counter()
    stack=[]
    path=Path(tag)
    for i,params in enumerate(rounds):
        q,rich,order,scale,it,method=params
        Y,B=space(n,s,r,X,pair,scale,order)
        rep=dict(order=order,scale=scale,method=method,reflection=pair,mode=mode)
        X=search(n,s,r,Y,B,q,it,method,rep,mode=mode,rich=rich)
        checks={a:area(n,s,r,X,a)[0] for a in [max(q,4),max(q*2,8),max(q*4,16)]}
        rep['checks']=checks
        rep['extrap']=(4*list(checks.values())[-1]-list(checks.values())[-2])/3
        if echo:print(tag,i,round(rep['seconds'],2),rep['calls'],rep['message'],round(rep['objective'],10),round(rep['extrap'],10),round(rep['approx_motion_backward'],5),flush=True)
        stack.append(rep)
        save(path.with_name(path.name+f'_{i:02d}.json'),n,s,r,X,dict(rounds=stack,area_estimate=rep['extrap']))
    return X,stack

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('input')
    ap.add_argument('tag')
    ap.add_argument('--m',type=int)
    ap.add_argument('--q',type=int,default=4)
    ap.add_argument('--mode',type=int,default=3)
    ap.add_argument('--asym',action='store_true')
    ap.add_argument('--it',type=int,default=600)
    ap.add_argument('--slsqp',action='store_true')
    ap.add_argument('--noise',type=float,default=0.)
    ap.add_argument('--seed',type=int,default=1)
    args=ap.parse_args()
    threadpool_limits(1)
    n,s,r,X=load(int(args.input) if args.input.isdigit() else args.input)
    if args.m:X=resamp(n,s,r,X,args.m)
    if args.noise:
        rg=np.random.default_rng(args.seed)
        X+=args.noise*rg.normal(size=X.shape);X[0,2]=0
    q=args.q;it=args.it
    print('start',n,s,len(X),'q',q,area(n,s,r,X,q)[0],flush=True)
    meth='SLSQP' if args.slsqp else 'L-BFGS-B'
    rounds=[(q,False,0,0.85,it,meth),(q,True,0.7,.8,it,meth),
            (q*2,True,0,1.,it,meth),(q*3,True,.5,.75,it,meth)]
    X,stack=evolve(n,s,r,X,args.tag,rounds,not args.asym,mode=args.mode)
    print('check',args.tag,slow(n,s,r,X,32),slow(n,s,r,X,64),flush=True)

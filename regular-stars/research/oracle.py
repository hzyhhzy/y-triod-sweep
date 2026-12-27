"""Numerical union area and first variations for rotational star sweeps."""
import numpy as np
import os, sys, time, json, ctypes as ct
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
sys.path.insert(0,str(BASE/"multi-shape-envelope-search"))
import geometry as geo
# The relaxed four-ray solution has a separate search program.
REF={i:HERE/"proofs"/(name+".json") for i,name in [(3,"b3"),(5,"a5"),(6,"a6"),(7,"a7"),(8,"a8")]}
REF[4]=BASE/'n4-envelope-search/joint40_from20.json'
C=ct.CDLL(str(HERE/'build'/('active.dll' if os.name=='nt' else 'active.so')))
ptr=ct.c_void_p
C.evaluate.argtypes=[ct.c_int]*3+[ct.c_double]+[ct.c_int]*2+[ptr]*4+[ct.c_int]
C.evaluate.restype=ct.c_double

def load(src):
    path=REF[src] if isinstance(src,int) else Path(src)
    d=json.loads(path.read_text(encoding="utf-8"))
    if "knots" in d:
        n=d["n"]
        rows=np.array(d["knots"],dtype=float)/d["scale"]
        rows[:,2]*=2*np.pi/(n*(n+1))
        return n,n+1,-2*np.pi/(n+1),rows
    data,z,f=geo.load(path)
    n=data["n_arms"];s=data["symmetry_order"]
    rot=data.get('sector_rotation',-2*np.pi/s)
    a=data.get('delta',2*np.pi/(n*s))*f
    return n,s,rot,np.column_stack((z.real,z.imag,a[:-1]))

def save(path,n,s,rot,X,extra=None,delta=None):
    delta=delta if delta is not None else 2*np.pi/(n*s)
    m=len(X)
    d={'kind':'rays','arm_length':1,'n_arms':n,'symmetry_order':s,'m':m,'sector_rotation':rot,
        'delta':delta,'sector_knots_re_im':X[:,:2].tolist(),'sector_orientation_fractions':np.r_[X[:,2]/delta,1].tolist(),
        'status':'Exploratory numerical sweep, not a global minimum.'}
    if extra:d.update(extra)
    path=Path(path);path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(d,indent=1)+'\n',encoding="utf-8")

def R(a):
    x,y=np.cos(a),np.sin(a)
    return np.array([[x,-y],[y,x]])
def close(n,s,rot,X,delta=None):
    return np.ascontiguousarray(np.vstack((X, np.r_[R(rot)@X[0,:2],X[0,2]+(2*np.pi/(n*s) if delta is None else delta)])),dtype=float)
def area(n,s,rot,X,q=4,mode=3,delta=None,trace=False,robust=True):
    data=close(n,s,rot,X,delta)
    g=np.zeros_like(data)
    info=np.zeros(8)
    tr=np.zeros((100000,12)) if trace else None
    def calc():
        return C.evaluate(n,len(X),s,rot,q,mode,data.ctypes.data,g.ctypes.data,info.ctypes.data,tr.ctypes.data if trace else None,len(tr) if trace else 0)
    A=calc()
    if robust and (abs(info[6])>3.e-9 or info[7]>2.e-8 or not 0.<A):
        rg=np.random.default_rng(201612)
        for amp in (2e-10,3e-9,5e-8,6e-7,1e-6,3e-6):
            xx=X+amp*rg.normal(size=X.shape);xx[0,2]=X[0,2]
            data=close(n,s,rot,xx,delta)
            A=calc()
            if abs(info[6])<3.e-9 and info[7]<2.e-8 and 0.<A:break
        else:
            A=100.+np.max(abs(data))
    g[0,:2]+=R(-rot)@g[-1,:2];g[0,2]+=g[-1,2]
    if trace:return A,g[:-1],info,tr[:int(info[4])]
    return A,g[:-1],info
def slow(n,s,rot,X,q):
    assert s==n+1 and np.isclose(rot,-2*np.pi/s)
    return geo.area(dict(kind='rays',n_arms=n,symmetry_order=s),X[:,0]+1j*X[:,1],np.r_[X[:,2]*(n*s/(2*np.pi)),1.],q)
def check(src):
    n,s,rot,X=load(src)
    print(f'n={n} m={len(X)}',flush=True)
    for q in (1,2,4,8,16,32,64):
        start=time.perf_counter()
        A,G,info=area(n,s,rot,X,q)
        elapsed=time.perf_counter()-start
        print('%3d  %.12f   %.2f ms  %s  |g|=%.4g'%(q,A,elapsed*1000,np.array2string(info[:6],precision=4),np.linalg.norm(G)),flush=True)
    rg=np.random.default_rng(127)
    X=X+rg.normal(size=X.shape)*1e-4;X[0,2]=0
    d=rg.normal(size=X.shape);d[0,2]=0
    for q in (2,6):
        A,G,info=area(n,s,rot,X,q)
        print('slow diff',A-slow(n,s,rot,X,q),'grad',np.sum(G*d), 'FD',[(area(n,s,rot,X+h*d,q)[0]-area(n,s,rot,X-h*d,q)[0])/(2*h) for h in [1e-7,1e-8,1e-9]], 'info',info,flush=True)
if __name__=='__main__':
    for n in REF:check(n)

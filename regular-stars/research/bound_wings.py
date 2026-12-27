"""Propose a conservative polygon for a relaxed cross path."""
from relax import *
import verify_wings as verify
def encode(X):
    T=verify.T
    xx=X.copy()
    xx[:,2]*=20/np.pi
    xx[-1,0]=xx[-1,:2]@R(-np.pi/5)[:,0]
    xx[-1,1]=0.
    knots=np.rint(xx*T).astype('int64').tolist()
    return knots
def decode(knots):
    Y=np.array(knots)/verify.T
    Y[:,2]*=np.pi/20
    Y[-1,:2]=Y[-1,0]*R(-np.pi/5)[:,0]
    return Y
def prepare(H,q,eps,sim,fold=False):
    T=verify.T
    knots=encode(H)
    X=decode(knots)
    g,rect,lines=strip(X,q,fold=fold)
    g=sh.buffer(g,eps,quad_segs=4)
    if not isinstance(g,sh.Polygon):
        g=max(sh.get_parts(g),key=lambda p:p.area)
    g=sh.Polygon(g.exterior)
    if sim:g=sh.simplify(g,eps*sim,preserve_topology=True)
    g=sh.orient_polygons(g)
    poly=np.rint(np.array(g.exterior.coords[:-1])*T).astype('int64').tolist()
    return dict(model='cross-strip-D5-v1',scale=T,half=knots,polygon=poly),g.area
def run(a):
    d=json.loads(Path(a.src).read_text())
    X=np.array(d['half'])
    t=time.perf_counter()
    v,area=prepare(X,a.q,a.eps,a.sim,a.fold)
    p=Path(a.dst);p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(v,separators=(',',':'))+'\n')
    print(p,'proposal',len(v['polygon']),area,'sec',round(time.perf_counter()-t,3),flush=True)
    if a.verify:verify.report(v,a.verbose)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('src');ap.add_argument('dst')
    ap.add_argument('--q',type=int,default=80);ap.add_argument('--eps',type=float,default=1e-6)
    ap.add_argument('--verify',action='store_true');ap.add_argument('--verbose',action='store_true')
    ap.add_argument('--sim',type=float,default=.2)
    ap.add_argument('--fold',action='store_true')
    run(ap.parse_args())

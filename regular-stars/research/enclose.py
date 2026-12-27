"""Propose outer integer polygons. Verification is separate, see verify.py."""
from pathlib import Path
import json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"multi-shape-envelope-search"))
import geometry as geo
import shapely
import verify
import argparse
def enclose(src,q,buffer,tol):
    T=verify.T
    raw=json.loads(Path(src).read_text(encoding="utf-8"))
    if "knots" in raw:
        n=raw["n"]
        assert raw["scale"]==T
        knots=raw["knots"]
        d=dict(n_arms=n,symmetry_order=n+1,arm_length=1,kind="rays")
    else:
        d,z,f=geo.load(src)
        n=d["n_arms"]
        assert d["symmetry_order"]==n+1 and d["arm_length"]==1
        knots=[[round(p.real*T),round(p.imag*T),round(t*T)] for p,t in zip(z,f[:-1])]
    z=np.array([complex(x/T,y/T) for x,y,_ in knots])
    f=np.array([t/T for _,_,t in knots]+[1.])
    g=geo.geometry(d,z,f,q)
    g=shapely.buffer(g,buffer,quad_segs=4)
    if g.geom_type=='MultiPolygon':
        g=max(g.geoms,key=lambda p:p.area)
    g=shapely.Polygon(g.exterior)
    if tol>0:g=shapely.simplify(g,tol*buffer,preserve_topology=True)
    g=shapely.orient_polygons(g)
    poly=[[round(x*T),round(y*T)] for x,y in list(g.exterior.coords)[:-1]]
    return dict(n=n,scale=T,knots=knots,polygon=poly),g.area
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("src");ap.add_argument("tag")
    ap.add_argument("--q",type=int,default=80)
    ap.add_argument("--buffer",type=float,default=3e-7)
    ap.add_argument("--tol",type=float,default=.25)
    ap.add_argument("--verify",action='store_true');ap.add_argument('--debug',action='store_true')
    args=ap.parse_args()
    cert,A=enclose(args.src,args.q,args.buffer,args.tol)
    path=Path(args.tag)
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(cert,separators=(',',':'))+'\n',encoding='utf-8')
    print(args.tag,'proposed',len(cert['polygon']),'vertices',A,flush=True)
    if args.verify:
        result=verify.report(cert,args.debug)
if __name__=='__main__':main()

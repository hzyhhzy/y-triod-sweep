"""Optional numerical generator for the auxiliary cover. See wcert.md."""
from pathlib import Path
import argparse,json,time
import numpy as np
import shapely as sh

def R(a):
    c,s=np.cos(a),np.sin(a)
    return np.array([[c,-s],[s,c]])
def banded_union(h,block=48):
    # Spatially neighbouring longitudinal slices are far quicker to merge first.
    chunks=[sh.union_all(h[i:i+block],grid_size=1e-12) for i in range(0,len(h),block)]
    return sh.union_all(chunks,grid_size=1.e-12)

def folded(z,u,a,Y):
    patches=[]
    v=np.diff(z);om=np.diff(Y[:,2])
    for j in range(4):
        e=u*1j**j
        h=np.ones_like(a) if j%2 else a
        d=a if j%2 else np.ones_like(a)
        y=z-1j*d*e
        c=np.divide(np.imag(v.conj()*e[:-1])+np.diff(d),om,out=np.ones_like(om)*2,where=np.abs(om)>1.e-15)
        f=np.divide(np.imag(v.conj()*e[1:])+np.diff(d),om,out=np.ones_like(om)*2,where=np.abs(om)>1.e-15)
        l=y[:-1]+np.clip(c,-h[:-1],h[:-1])*e[:-1]
        r=y[1:]+np.clip(f,-h[1:],h[1:])*e[1:]
        for t in [-1.,1.]:
            side=y+t*h*e
            vals=np.column_stack((l,r,side[1:],side[:-1]))
            p=sh.polygons(np.stack((vals.real,vals.imag),axis=2))
            bad=~sh.is_valid(p)
            if bad.any():p[bad]=sh.make_valid(p[bad])
            p=p[sh.area(p)>1.e-20]
            if len(p):patches.append(banded_union(p))
    return patches

def strip(X,q=1,angle=np.pi/5,order=5,mirror=True,fold=False):
    Y=np.concatenate([np.linspace(a,b,q,endpoint=False) for a,b in zip(X,X[1:])]+[X[-1:]])
    z=Y[:,0]+1j*Y[:,1]; u=np.exp(1j*Y[:,2]); a=Y[:,3]
    rect=z[:,None]+u[:,None]*(a[:,None]*np.array([1,-1,-1,1])+1j*np.array([1,1,-1,-1]))
    if fold:
        h=folded(z,u,a,Y)+[sh.Polygon(np.column_stack((rect[0].real,rect[0].imag)))]
    else:
        vertices=np.column_stack((rect[:-1],rect[1:]))
        h=sh.convex_hull(sh.multipoints(np.stack((vertices.real,vertices.imag),axis=2)))
    outer=banded_union(h)
    # split the horizontal patches at a fold. For small interval changes
    # we interpolate endpoint and fold curves separately.
    lines=(z[:,None]+(u*(1-a))[:,None]*np.array([-1.,1.]))
    v=z[1:]-z[:-1]
    om=np.diff(Y[:,2])
    c=np.divide(np.imag(v.conj()*u[:-1]),om,out=np.ones_like(om)*2,where=np.abs(om)>1.e-15)
    d=np.divide(np.imag(v.conj()*u[1:]),om,out=np.ones_like(om)*2,where=np.abs(om)>1.e-15)
    e=z[:-1]+np.clip(c,a[:-1]-1,1-a[:-1])*u[:-1]
    f=z[1:]+np.clip(d,a[1:]-1,1-a[1:])*u[1:]
    patches=[]
    for j in range(2):
        vv=np.column_stack((e,f,lines[1:,j],lines[:-1,j]))
        h=sh.polygons(np.stack((vv.real,vv.imag),axis=2))
        mask=~sh.is_valid(h)
        if mask.any():h[mask]=sh.make_valid(h[mask])
        patches.extend(h)
    central=banded_union(patches)
    def d5(poly):
        images=[]
        for i in range(order):
            for s in ([-1.,1.] if mirror else [1.]):
                W=np.diag([1,s])@R(-i*2*np.pi/order).T
                images.append(sh.transform(poly,lambda u: u@W))
        return sh.union_all(images,grid_size=1e-12)
    g=sh.buffer(d5(outer),0.);l=sh.buffer(d5(central),0.)
    return sh.union(g,l,grid_size=1e-12),g,l

"""Exact geometric obstruction to rotating the rigid cross in the blue cover alone.

Usage: python verify_strip.py
Only rational arithmetic is needed. The certificate polygon itself is checked
independently by verify_recipe.py. See cross-existence.md.
"""
from fractions import Fraction as F
import json
from pathlib import Path
from verify import T,require
def x_interval(p,lo,hi):
    """Extreme abscissas of the polygon intersected with lo <= y <= hi, in grid units."""
    v=[F(x) for x,y in p if lo<=y<=hi]
    for (x,y),(a,b) in zip(p,p[1:]+p[:1]):
        for r in {lo,hi}:
            if min(y,b)<r<max(y,b):
                v.append(x+F((r-y)*(a-x),b-y))
    require(v,'missing slab')
    return min(v)/T,max(v)/T
def check(d):
    require(d['scale']==T and d['model']=='cross-strip-D5-v1','certificate model')
    p=d['polygon']
    require(all(type(x)==type(y)==int for x,y in p),'integer vertices required')
    lo=min(y for x,y in p)+T
    hi=max(y for x,y in p)-T
    require(lo<=hi,'empty centre interval')
    x0,x1=x_interval(p,lo,hi)
    require(x1-x0<F('1.953'),'slab too wide')
    l,r=x_interval(p,0,0)
    a,y,t,h=d['half'][0]
    require(y==t==0,'horizontal start required')
    left=l-(F(a,T)-1);right=F(a,T)+1-r
    require(F('.06993')<left<F('.06994') and F('.06993')<right<F('.06994'),'unexpected start')
    # The horizontal line at y=0 crosses the polygon in one closed interval.
    hits=set()
    for (x,y),(a,b) in zip(p,p[1:]+p[:1]):
        if y==0:hits.add(F(x,T))
        if y*b<0:hits.add(F(x,T)-F(y*(a-x),T*(b-y)))
        require(y or b,'horizontal boundary interval')
    require(hits=={l,r},'multiple horizontal intervals')
    # For every angle |theta| <= 1/50, the sliding bar in the first
    # or last half-sector has a terminal subsegment outside the cover.
    a=F(1,50)
    c=1-a*a/2
    require(all(abs(y)<F('1.225')*T for x,y in p),'height of polygon')
    H=F('1.225')-c+a
    u,v=x_interval(p,-H*T,H*T)
    require(v-u<F('1.959') and 2*c-(v-u)>2*a,'angular strip too wide')
    require(79*2*a>F(22,7),'orientation coverage')
    return (F(lo,T),F(hi,T)),(x0,x1),(l,r),(left,right)
if __name__=='__main__':
    d=json.loads((Path(__file__).parent/'proofs/wfold2.json').read_text())
    y,x,line,length=check(d)
    for label,values in [('centre y',y),('slab projection',x),('width',(x[1]-x[0],)),('cut at zero',line),('protruding lengths',length)]:
        print(label,*values,'approx.',*(format(float(v),'.15f') for v in values))

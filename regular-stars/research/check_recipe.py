"""Consistency checks for the random-access sampler. Not used as a proof."""
from fractions import Fraction as F
from recipe import *
import random
def checks():
    for lv in ((1,),(2,3),(5,),(6,3,2),(7,4)):
        d=(F(2,17),F(1,9));h=F(7,100)
        z=(0,0)
        for i in range(size(lv)):
            a,b,s=lookup(lv,h,d,i)
            assert a==z and s in (1,-1)
            assert abs(b[1]-a[1])<=(1+h)*abs(b[0]-a[0])
            z=b
        assert z==d
    print('rational subtrees: passed')
    for lv in ((15,),(68,9),(150,17)):
        g=random.Random(43541)
        r=Recipe(levels=lv,digits=100)
        err=r.f('1.e-87')
        assert abs(r.slide(0,0)[1])<err
        assert abs(r.slide(r.count,1)[1]-2*r.pi)<err
        assert abs(r.slide(0,0)[0]-r.slide(r.count,1)[0])<err
        for j in [r.half*i for i in range(1,40)]+[r.width*i for i in r.steps[1:-1]]+[g.randrange(1,r.count)for _ in range(95)]:
            z,t=r.stroke(j-1,1);Z,T=r.stroke(j,0)
            assert abs(t-T)<err
            u=r.exp(1j*t)
            if j%r.half:
                a=(z-Z)/u
                assert min(abs(a.real),abs(a.imag))<err
            else:
                c=r.node(j//r.half,False)[0];d=r.node(j//r.half-1,True)[0]
                assert abs(c-d)<err
                for a in ((z-c)/u,(Z-c)/u):assert min(abs(a.real),abs(a.imag))<err
            assert abs(r.slide(j,0)[0]-z)<err and abs(r.slide(j,1)[0]-Z)<err
        print(lv,'angular lifting, sides and seams: passed')
if __name__=='__main__':checks()

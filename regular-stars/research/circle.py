"""Asymptotic sweep coefficient for a circular path, independent of discrete search."""
import numpy as np
from scipy.optimize import minimize_scalar,brentq
from math import pi,sin,cos,acos
from math import asin,sqrt
from scipy.integrate import quad
def S(t):return .5*t+.25*sin(2*t)
def deficit(b,verbose=False):
    if b<=1:return pi*b*b
    a=acos(1/b)
    L=b*sin(a)-a
    if L>=pi:return -1e6
    c=brentq(lambda t:t-b*sin(t)-L,a,pi)
    ans=2*b*(b*(pi/2-S(a)-S(c))+sin(a)+sin(c))
    if verbose:print(f'{b:.10f}  {a:.8f}  {c:.8f}  {L:.8f}  {ans:.10f}')
    return ans
def continuous(n,b):
    B=b/n
    assert n>2*b
    def f(t):
        rho2=1+2*B*cos(t)+B**2
        k=B/sqrt(rho2)
        def v(x):return x-(n+1)*asin(k*sin(x))
        Q=abs(v(t))
        if k*(n+1)>1:
            xm=acos(sqrt(max(0.,(1./k**2-1)/((n+1)**2-1))))
            Q=max(Q,abs(v(min(t,xm))))
        return min(pi,Q)*sin(t)
    return pi*(1-B)**2+2*B*quad(f,0,pi,epsabs=1.e-12,epsrel=1.e-12,limit=250)[0]
if __name__=='__main__':
    for b in [1.2,1.3,1.4,1.42,1.5,1.6,1.7,1.8,1.9,2,2.1,2.2,2.5]:
        deficit(b,True)
    sol=minimize_scalar(lambda z:-deficit(z),bounds=(1.00001,3),method='bounded',options={'xatol':1e-13})
    deficit(sol.x,True)
    b=sqrt(1+(pi/2)**2)
    for n in [4,5,6,7,8,9,10,12,20,50,100,200,500,1000,2000,5000,10000,20000]:
        f=continuous(n,b)
        r=minimize_scalar(lambda z:continuous(n,z),bounds=(.4,min(3,n/2-.00001)),method='bounded')
        print(f'{n:5d} A={f:.10f} nD={n*(pi-f):.7f} second={n*(2*pi-n*(pi-f)):.6f} opt={r.fun:.9f} opt_b={r.x:.6f}')
    print('expected second',3*pi+pi**3/12)

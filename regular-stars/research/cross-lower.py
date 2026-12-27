"""Exact interval proof of the two half-plane estimates. Standard library only."""
from fractions import Fraction as F
from math import isqrt

def check(v):
    if not v:raise AssertionError
def positive(x):
    return max(0,x)
def norm(t):
    """Nonnegative rational parametrization of the unit quarter circle."""
    return (1-t*t)/(1+t*t),2*t/(1+t*t)
def cap(A,B,u):
    if A<0 or B<0:raise ValueError
    if A==B==0:return int(u>=0)
    if A==0 or B==0:return min(1,max(0,u/(A+B)))
    return (positive(u)**2-positive(u-A)**2-positive(u-B)**2+positive(u-A-B)**2)/(2*A*B)

def bound(low,high,ab,d):
    # eta = 2 atan(t) with t in [low,high].
    c1,s0=norm(low)
    c0,s1=norm(high)
    a,b=ab
    L,U=a*c1,b*s1
    return a*b*(cap(L,U,d)+cap(L,U,d+min(a*c0,b*s0)))
def angles(d=F(9,25),target=F(3,5)):
    widths=[(i,norm(F(1000-i,1000+i))) for i in range(180,430,2)]
    # Choice and search order of witnesses do not enter the proof.
    todo=[(F(0),F(415,1000))]
    check(norm(todo[0][1])[0] < norm(todo[0][1])[1])
    intervals=0;lowest=F(1)
    while todo:
        x,y=todo.pop()
        check(y-x>F(1,10**12))
        mid=(x+y)/2
        # Near the best width the next closest rational shape succeeds too.
        guess=int(188+355*mid)
        for i,ab in sorted(widths,key=lambda z:abs(z[0]-guess)):
            value=bound(x,y,ab,d)
            if value>target:
                lowest=min(lowest,value);intervals+=1
                break
        else:
            todo.extend([(x,mid),(mid,y)])
    print(intervals,"intervals all passed, 2 x min >=",
          (2*lowest*10**10)//1,"/ 10000000000")
    check(lowest>target)
def core(d=F(9,25),target=F(6,5)):
    # Jung and the integral of the support function. D=2d.
    c=F(isqrt(((1-d*d/3)*10**24)//1),10**12)
    check(c**2<=1-d*d/3 and c>d)
    check(F(31415,10000)*(c-d)**2>target)
    # Half-angle overlap for a point missed by all rotations
    check(F(9,10)**2 < (2+F(14,10))/4)
    check(F(31415,10000)*(F(3,4)*(F(16,25)-4*d*d)+F(7,8)*F(9,25))>target)
    print('small diameter inequalities passed')

if __name__=='__main__':
    core();angles()

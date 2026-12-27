from verify_tips import *
def pieces(p,q,r):
    a,b=p;c,d=q
    ca,cb=orient(c,d,a),orient(c,d,b);ac,ad=orient(a,b,c),orient(a,b,d)
    if ca!=cb and ac!=ad:
        k=(ca*T//(ca-cb)+ac*T//(ac-ad))//2
        if 0<k<T:
            e,f=split(p,q,k,T)
            if cost((a,e),(c,f),r+1)+cost((e,b),(f,d),r+1)<cost(p,q,r):
                return [enclose((a,e),(c,f),r+1),enclose((e,b),(f,d),r+1)]
    return [enclose(p,q,r)]
def extract(d,thin=20000000,verbose=False,part=0):
    chips=[];low=0;stats=[0]*4
    def emit(k,i,price,p,q,r):
        nonlocal low
        stats[k-1]+=price
        if price<10**19:low+=price
        else:
            for h in pieces(p,q,r):chips.append((k,i,h))
    _,a,n,z,s=check(d,verbose,False,emit,thin,part)
    if verbose:print('body',a/(2*T*T),'caps',len(chips),'unmerged',sum(stats)/(2*T*T),'groups',[x/(2*T*T)for x in stats],flush=True)
    return a,low,chips
def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('src');p.add_argument('dst')
    p.add_argument('--rad',type=int,default=20000000)
    a=p.parse_args();d=json.loads(Path(a.src).read_text())
    b,c,chips=extract(d,a.rad,True)
    Path(a.dst).write_text(json.dumps(dict(base=b,err=c,pieces=chips),separators=(',',':')))
if __name__=='__main__':main()

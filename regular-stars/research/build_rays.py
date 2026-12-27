"""Make a standalone bilingual player from one checked rigid motion for each ray count.
Run python build_rays.py --verify for a fresh certificate replay.
"""
import sys,re,json,hashlib
from fractions import Fraction as F
from pathlib import Path
import base64
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'rotation-player.html'
PROOFS=ROOT/'proofs'
REPO=ROOT.parents[1]
def read(p):return json.loads(p.read_bytes())
def vint(buf,n):
    assert isinstance(n,int) and 0<=n<=2**50
    while n>=128:
        buf.append(n%128+128)
        n//=128
    buf.append(n)
def encode(rings):
    data=bytearray()
    last=[0,0]
    for h in rings:
        line=[]
        for xy in h:
            z=tuple((a+500000)//1000000 for a in xy)
            if not line or z!=line[-1]:line.append(z)
        if len(line)>1 and line[0]==line[-1]:line.pop()
        if len(line)<2:continue
        vint(data,len(line))
        for xy in line:
            for k,r in enumerate(xy):
                t=r-last[k];last[k]=r
                vint(data,2*abs(t)-(t<0))
    return base64.b64encode(data).decode('ascii')
def shellarea(d):
    p=d['polygon']
    return F(sum(x*b-y*a for (x,y),(a,b) in zip(p,p[1:]+p[:1])),2*d['scale']**2)

from verify_recipe import rows,calc_table,decimal,PREVIEW,PAD
from verify import T
FILES=['b3','wfold2','a5','a6','a7','a8']
EXPECTED=['1.7639916','2.0084920','2.2053341','2.3144530','2.4237993','2.4960788']
LOWER=['2π/9','6/5','1.2657342','1.3213257','1.3144299','1.3624414']

def digest(path):
    return hashlib.sha256(path.read_text(encoding='utf-8').encode('utf-8')).hexdigest()

def solid(key):
    # Keep the published circumradius-one paths and guarded display outlines.
    meta=read(PROOFS/(key+'-display.json'))
    src=REPO/meta['source']
    d=read(src)
    n=d['n_sides']
    assert d['symmetry_order']==n+1 and d['circumradius']==1
    pts=d['sector_knots_re_im']
    angles=d['sector_orientation_fractions']
    assert angles[0]==0 and angles[-1]==1 and len(angles)==len(pts)+1
    knots=[[x,y,f] for (x,y),f in zip(pts,angles)]
    poly=[[round(x*1e9)*10**6,round(y*1e9)*10**6] for x,y in meta['outline']]
    poly=[v for i,v in enumerate(poly) if v!=poly[i-1]]
    return dict(id=key,kind='solid',n=n,path=knots,phase=d['vertex_phase'],
                mesh=encode([poly]),vertex=len(poly),estimate=d['area_estimate'],
                candidate=meta['source'],sha256=digest(src))
def exact(x):
    a=decimal(x,31).rstrip('0')
    assert F(a)==x
    return a
def payload(check=False):
    records=[]
    for n,tag in enumerate(FILES,3):
        path=PROOFS/(tag+'.json')
        data=read(path)
        assert data['scale']==T
        A=shellarea(data)
        k=data['half'] if n==4 else data['knots']
        assert max(abs(x) for line in k for x in line)<2**53 and k[0][2]==0
        d=dict(id=tag,n=n,path=k,mesh=encode([data['polygon']]),vertex=len(data['polygon']),
               sha256=digest(path),area=exact(A),kind='rays',lower=LOWER[n-3],
               candidate=path.relative_to(REPO).as_posix())
        if check:
            if n==4:
                import verify_wings
                a,count,depth=verify_wings.check(data,pad=PAD)
            else:
                import verify
                a,count,depth=verify.check(data)
            assert F(a,2*T*T)==A
            print('Pass n =',n,'cells',count,'depth',depth,flush=True)
        if n==4:
            from verify_strip import check as check_strip
            _,_,_,ends=check_strip(data)
            tab=list(rows(data))
            assert all(M>0 for M,*_ in tab)
            B,N,V=calc_table(tab,A,PREVIEW,False)
            assert B<F('2.0084920') and N.bit_length()==1606421
            assert 10**483580 < N < 10**483581
            assert sum(ends)>F('.1398622') and (B-A)/sum(ends)<F('.0000001742')
            d.update(levels=PREVIEW,cells=[r[0] for r in tab],extra=exact(B-A),turnBits=N.bit_length(),variation=decimal(V,6))
        else:
            assert data['n']==n
            B=A
        d.update(full=exact(B),bound=decimal(B,7))
        assert F(d['bound'])>B and d['bound']==EXPECTED[n-3],(n,d['bound'])
        records.append(d)
    return records+[solid("triangle"),solid("square")]
def source(name):
    return (ROOT/name).read_text(encoding='utf-8')
def page(records):
    css=source('player.css')
    code=source('rays-model.js')
    viewer=source('rays.html.in')
    viewer=viewer.replace('/*__APP__*/','\n'.join(source(f) for f in ('rays-words.js','rays-render.js','rays-app.js')))
    choices=[]
    for d in records[:6]:
        n=d["n"]
        choices.append(f'<button class="variant" data-n="{n}" aria-pressed="{str(n==4).lower()}"><span>{n} rays</span><b>{d["bound"]}</b></button>')
    solids=[]
    for d in records[6:]:
        key=d['id']
        solids.append(f'<button class="variant solid" data-n="{key}" aria-pressed="false"><span>{key.title()}</span><b>{d["estimate"]:.5f}</b></button>')
    for token,text in [('__SOLIDS__','\n    '.join(solids)),('__BASE_CSS__',css),('__CHOICES__','\n    '.join(choices)),('__POINTERS__',source('gestures.js')),('__MODEL__',code),('__DATA__',json.dumps(records,separators=(',',':'),ensure_ascii=True))]:
        assert viewer.count(token)==1,token
        viewer=viewer.replace(token,text)
    assert '<script src=' not in viewer and 'http://' not in viewer and not re.search(r'__[A-Z_]+__',viewer)
    return viewer
def build(check=False):
    records=payload(check)
    viewer=page(records)
    candidate=OUT.with_suffix('.next.html')
    candidate.write_bytes(viewer.encode('utf-8'))
    candidate.replace(OUT)
    print(OUT,OUT.stat().st_size,'bytes')
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true',help='replay the integer upper-bound proofs for all six stars')
    build(parser.parse_args().verify)

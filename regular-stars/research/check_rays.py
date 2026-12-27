"""Sanity checks of the embedded formulas and data, independent of a browser.
For a rigorous area replay use python build_rays.py --verify.
"""
from html.parser import HTMLParser
class Parser(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.tokens=[];self.stack=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag not in ('input','meta','br','hr','img','link','source','wbr'):self.stack.append(tag)
        if tag=='script':assert 'src' not in attrs
        if 'id' in attrs:self.ids.append(attrs['id'])
        for k in ('data-i','data-a'):
            if k in attrs:self.tokens.append(attrs[k])
    def handle_endtag(self,tag):
        if self.stack and self.stack[-1]==tag:self.stack.pop()
        else:raise ValueError((tag,self.stack[-4:]))

from build_rays import OUT,PROOFS,ROOT,payload,page
from fractions import Fraction as F
from recipe import lookup,size
import cmath,json,math,subprocess,re,random
def test():
    html=OUT.read_text(encoding='utf-8')
    parser=Parser();parser.feed(html);parser.close()
    assert not parser.stack and len(set(parser.ids))==len(parser.ids)
    assert html.count('class="variant"')==6
    assert not re.search(r'\bid="(history|level|overlay)"',html)
    a,model,ui=re.findall(r'<script[^>]*>(.*?)</script>',html,re.S)
    data=json.loads(a)
    assert [d['n'] for d in data[:6]]==list(range(3,9))
    assert [d['id'] for d in data[6:]]==['triangle','square']
    assert '<html lang="en">' in html
    expected=payload(False)
    assert data==json.loads(json.dumps(expected)) and html==page(expected)
    assert set(re.findall(r"""\$\(['"]([\w-]+)['"]\)""",ui))<=set(parser.ids)|{'scaleBar','scaleValue','scaleNote','tipMsg'}
    assert not re.search('__([A-Z_]{3,})__',html)
    for s in (model,ui):subprocess.run(['node','--check','-'],input=s,encoding='utf-8',check=True)
    for v in set(parser.tokens)|set(re.findall(r"""\bt\(['"](\w+)['"]\)""",ui)):
        assert re.search(r'\b'+v+r'\s*:\s*\[',ui.split('const $=',1)[0]),v
    print('Document, controls, both language tables, data and script syntax OK.')
    gen=random.Random(86231)
    plain=[]
    for g,d in enumerate(data):
        n=d['n']
        if d['id']=='wfold2':continue
        T=1 if d['kind']=='solid' else 10**15;delta=2*math.pi/(n*(n+1));omega=cmath.exp(-2j*math.pi/(n+1))
        knots=[(complex(x,y)/T,delta*f/T)for x,y,f in d['path']]
        m=len(knots)
        knots.append((knots[0][0]*omega,delta))
        for i in range(n*(n+1)*m):
            j,k=divmod(i,m)
            f=gen.random()
            p,v=knots[k];q,w=knots[k+1]
            z=(p*(1-f)+q*f)*omega**j;t=v*(1-f)+w*f+delta*j
            plain.append([g,i,f,z.real,z.imag,t])
    testtrees=[]
    for levels in ([1],[2],[3,2],[4,3,2],[5,2,1],[6,3],[6,5,1]):
        vals=[];h=F(7,100);dp=F(2,17);dq=F(1,9)
        for j in range(size(levels)):
            (x,y),(a,b),sgn=lookup(levels,h,(dp,dq),j)
            vals.append([float(x),float(y),float(a-x),float(b-y),sgn])
        testtrees.append([levels,vals])
    geometry='const {hair}=RayModel;'+ui[ui.index('function exposed('):ui.index('function highlight(')]
    js=model+'\n'+geometry+'\n'+r"""
const fs=require('fs');
const {data,plain,checks}=JSON.parse(fs.readFileSync(0,'utf8'));
const mm=data.map(d=>RayModel.make(d));
const must=(x,s='assertion')=>{if(!x)throw Error(s)};
const near=(a,b,e=6e-13)=>must(Math.abs(a-b)<e,String(a)+' != '+String(b));
const close=(a,b)=>{for(const k of ['x','y','t'])near(a[k],b[k])};
for(const [n,i,f,x,y,t] of plain)close(mm[n].pose(BigInt(i),f),{x,y,t});
let count=0;
for(const [ks,expected] of checks){
  const tree=RayModel.indexer(ks);
  let j=0,p=0,q=0;
  for(let i=0n;i<(1n<<tree.bits);i++){
    const a=tree.at(.07,2/17,1/9,i);
    near(a.p,p);near(a.q,q);
    if(a.hold)continue;
    const [x,y,dx,dy,sign]=expected[j++];
    for(const [u,v] of [[x,a.p],[y,a.q],[dx,a.dp],[dy,a.dq]])near(u,v);
    must(sign===a.side,'side');must(Math.sign(a.dp)===a.dir,'sign');
    p=a.p+a.dp;q=a.q+a.dq;
    count++;
  }
  near(p,2/17);near(q,1/9);must(j===expected.length);
}
console.log(plain.length+' plain intervals, '+count+' independent rational tree strokes OK.');
const m=mm[1];
let seams=0;
for(const g of mm){
 let c=0;
 RayModel.decode(g.data.mesh,p=>{c+=p.length/2;for(const x of p)must(Number.isFinite(x)&&Math.abs(x)<1.6)});
 must(c===g.data.vertex,'lost vertices '+g.data.id);
 for(let f=0;f<=300;f++){
   const [a,b]=g.position(f/300);
   near(g.progress(a,b),f/300,1e-12);must(a>=0n&&a<=g.N);
 }
 const z=g.pose(0n,0);
 for(let j=0;j<=g.n;j++){
   const a=g.pose(BigInt(j)*g.N,0);
   close(a,{...z,t:z.t+j*2*Math.PI/g.n});
 }
 const n=g.N*BigInt(g.n);
 const step=g.cross?g.M:g.P.length-1;
 for(let j=0;j<g.maxAddr;j+=step){
   const i=g.address(j);
   if(i!==0n)close(g.pose(i-1n,1),g.pose(i,0));
   seams++;
 }
}
console.log(seams+' sector boundaries, meshes, timing and labelled full 360-degree closures OK.');
const w=m.width,one=1n,end=w-1n;
for(const x of [0,1,2,32,43,54,55,56]){
 for(const j of [0,1,2,9,17,39]){
   let off=j%2?m.M-1-m.C[x]:m.C[x];
   const address=m.address(j*m.M+off);
   for(const i of [0n,1n,2n,16n,17n,18n,19n,20n,w/2n-1n,w/2n,w/2n+1n,w/3n,w/3n+1n,end-2n,end-1n,end]){
     const a=m.pose(address+i,0),b=m.pose(address+i,1);
     const next=m.pose(address+i+1n,0);close(next,b);
     if(a.slide){
       near(b.t,a.t);near((b.x-a.x)*Math.sin(a.axis)-(b.y-a.y)*Math.cos(a.axis),0);
     }
   }
 }
}
for(let j=0;j<160;j++){
  const [i,r]=m.position((j+.19)/160),p=m.pose(i,r),q=m.pose(i,0),b=m.pose(i,1);
  must(p.slide,'overview should select a slide');near(Math.hypot(q.x-b.x,q.y-b.y),2*p.h);
  near(p.t,b.t);near(p.x,(1-r)*q.x+r*b.x);near(p.y,(1-r)*q.y+r*b.y);
}
console.log('Wide-index traversal, full-size slides, local steps, mirrors and cell boundaries OK.');
let poly;RayModel.decode(m.data.mesh,p=>{poly=p});
const outset=exposed(m.pose(0n),poly);
must(outset.length===2);
near(outset[0][1]-outset[0][0],.069931108469262,1e-9);
near(outset[1][1]-outset[1][0],.069931108472197,1e-9);
const finalPrimary=m.slots-(1n<<(m.tree.bits-BigInt(m.data.levels[0])));
for(const j of [0,1,2,3,4,5,6,7,8,9])for(const k of [0,9,17,24,29,48,54,56]){
 const l=Math.floor(m.data.cells[k]*.413),rev=!!(j%2),v=m.C[k]+l;
 const base=m.address(m.M*j+(rev?m.M-1-v:v));
 for(const sign of [-1,1]){
   const end=sign===1,b=hair(m,j,k,l,sign);
   const i=end?2n*finalPrimary+1n:1n;
   const p=m.pose(base+(rev?w-1n-i:i),Number(end!==rev));
   near(b.x,p.x+sign*Math.cos(p.axis));near(b.y,p.y+sign*Math.sin(p.axis));
   near(Math.hypot(b.x-b.u,b.y-b.v),2*p.h);
 }
}
console.log('Both initial protrusions and 160 representative rod tips match physical poses.');
"""
    run=subprocess.run(['node','-e',js],input=json.dumps(dict(data=data,plain=plain,checks=testtrees)),encoding='utf-8',capture_output=True)
    if run.stdout:print(run.stdout,end='')
    if run.returncode:raise RuntimeError(run.stderr[:2500])
if __name__=='__main__':test()

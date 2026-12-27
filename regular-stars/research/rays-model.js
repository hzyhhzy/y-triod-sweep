/* Rigid motions with a continuously lifted angle. The area proof uses integers
   and rationals outside this drawing code. See proof-method.md and dyadic-proof.md. */
const RayModel=(()=>{
 const T=1e15,TAU=2*Math.PI,deg=TAU/360;
 function rotate(x,y,a){
   const c=Math.cos(a),s=Math.sin(a);return [c*x-s*y,s*x+c*y];
 }
 const blend=(a,b,f)=>a.map((x,i)=>x+(b[i]-x)*f);
 function find(a,v){
   let l=0,h=a.length-1;
   while(h-l>1){const m=(l+h)>>1;if(a[m]<=v)l=m;else h=m}
   return l;
 }
 function decode(str,consume){
   const bytes=atob(str);let i=0,x=0,y=0;
   function v(){
     let k=0,f=1,b;
     do{b=bytes.charCodeAt(i++);k+=f*(b&127);f*=128}while(b>=128);
     return k;
   }
   function d(){const u=v();return u%2?-(u+1)/2:u/2}
   while(i<bytes.length){
     const n=v(),a=new Float64Array(n*2);
     if(n<2||n>100000)throw Error('Corrupt mesh');
     for(let j=0;j<2*n;j+=2){x+=d();y+=d();a[j]=x*1e-9;a[j+1]=y*1e-9}
     consume(a);
   }
   if(i!==bytes.length)throw Error('Invalid mesh');
 }
 function star(data){
   const n=data.n,S=n+1,delta=TAU/(n*S),m=data.path.length,N=BigInt(S*m);
   const solid=data.kind==='solid';
   const unit=solid?1:T;
   const P=data.path.map(([x,y,f])=>[x/unit,y/unit,delta*f/unit]);
   P.push([...rotate(P[0][0],P[0][1],-TAU/S),delta]);
   let back=0,rev=0,best=Infinity;
   for(let i=0;i<m;i++){
     const turn=P[i+1][2]-P[i][2];
     back+=Math.max(0,-turn);
     if(turn<best){best=turn;rev=i}
   }
   function pose(i,f=0){
     if(i===N*BigInt(n)){i--;f=1}
     const j=Math.floor(Number(i)/m),k=Number(i)%m;
     const v=blend(P[k],P[k+1],f),[x,y]=rotate(v[0],v[1],-TAU*(j%S)/S);
     const turn=P[k+1][2]-P[k][2];
     return {x,y,t:v[2]+j*delta,turn,source:k,cell:Number(i),slide:turn===0};
   }
   const position=f=>{const z=f*Number(N),i=Math.floor(z);return [BigInt(i),z-i]};
   return {data,n,N,P,pose,solid,phase:data.phase||0,back:back*S/deg,rev,position,cross:false,maxAddr:Number(N)*n,
     address:i=>BigInt(i),progress:(i,f)=>(Number(i)+f)/Number(N),per:Number(N),bits:0n};
 }
 function transform(j,z){
   const pair=Math.floor((j+1)/2),sign=(j%2)?-1:1;
   const b=-(pair%5)*72*deg,[x,y]=rotate(z[0],sign*z[1],b);
   return {x,y,t:pair*18*deg+sign*z[2],axis:b+sign*z[2],h:z[3],j};
 }
 /* Each depth k consumes k bits (one colour bit and k-1 path bits).
    Every leaf is followed by the whole replacement of the jump to its
    successor if it has one. The last slot in a subtree is always a hold.
    This lets a jump use exactly 2^remaining-1 slots. Waiting never adds area.
    Pull out only the high bits that affect subpixel coordinates. The sign
    of a rotation is tracked separately, even when its magnitude underflows. */
 function indexer(levels){
   let bits=1n;
   const index=Array(levels.length);
   for(let i=levels.length-1;i>=0;i--){
     const k=levels[i],d=BigInt(k-1),keep=Math.min(52,k-1);
     index[i]={k,d,keep,skip:d-BigInt(keep),rest:bits,mask:(1n<<bits)-1n,last:(1n<<d)-1n};
     bits+=BigInt(k);
   }
   function at(h,P,Q,address){
     let p=0,q=0,dp=P,dq=Q,side=0,dir=0,comp=0;
     for(const {k,d,keep,skip,rest,mask,last} of index){
       const word=address>>rest,tail=address&mask;
       side=(word>>d)===0n?-1:1;
       const ord=side===-1?word:(word&last);
       const step=2*h/(k+3),start=1-h*(k-1)/(k+3);
       const left=(dp+dq/start)/2,right=(dp-dq/start)/2;
       let a=start,s=side===-1?left:right;
       // A nested displacement is (jump, comp*jump). Its new root
       // coefficient has the sign of jump iff side === -comp.
       if(comp===0)dir=Math.sign(s);
       else dir=h===0||k===1?(side===-comp?dir:0):dir*(side===-comp?1:-1);
       if(side===1){p+=left;q+=start*left}
       const finish=tail!==0n&&ord===last;
       if(finish){
         return {p:p+s,q:q-side*start*s,dp:0,dq:0,side,dir:0,hold:true};
       }
       let prefix=ord>>skip,depth=k-1;
       if(tail!==0n){
         // The next leaf changes its first bit at the common ancestor.
         // Only a carry into the retained prefix can change a visible point.
         if(!skip||((ord+1n)>>skip)!==prefix){
           let v=prefix;
           depth=keep-1;
           while((v&1n)!==0n){v>>=1n;depth--}
         }
       }
       let path=Number(prefix);
       const stop=Math.min(depth,keep);
       for(let j=0;j<stop;j++){
         const b=a+step,child=s*(1+a)/(2*(1+b)),jump=s*step/(1+b);
         const bit=2**(keep-1-j);
         if(path>=bit){path-=bit;p+=child+jump;q+=side*(jump-b*child)}
         s=child;a=b;
       }
       if(tail===0n){
         if(depth>keep)s=0;
         return {p,q,dp:s,dq:-side*a*s,side,dir,hold:false};
       }
       if(depth<keep){
         const b=a+step,child=s*(1+a)/(2*(1+b));
         p+=child;q-=side*b*child;dp=s*step/(1+b);
       }else dp=0;
       dq=side*dp;comp=side;
       if(h===0)dir=0;
       address=tail-1n;
     }
     return {p,q,dp,dq,side:-side,dir,hold:false};
   }
   return {bits,at};
 }
 function cross(data){
   const n=4,tree=indexer(data.levels),bits=tree.bits+1n;
   const P=data.path.map(([x,y,f,h])=>[x/T,y/T,9*deg*f/T,h/T]);
   const e=P.at(-1);[e[0],e[1]]=rotate(e[0],0,-36*deg);
   const C=[0];for(const v of data.cells)C.push(C.at(-1)+v);
   const M=C.at(-1),per=M*10,N=BigInt(per)<<bits,top=BigInt(4*per)<<bits;
   const width=1n<<bits,last=width-1n,slots=width>>1n;
   const cache=new Map();
   function cell(c){
     if(cache.has(c))return cache.get(c);
     const j=Math.floor(c/M),rev=!!(j%2),l=rev?M-1-c%M:c%M;
     const k=find(C,l),count=data.cells[k],A=P[k],B=P[k+1],off=(l-C[k])/count;
     const v=blend(A,B,off),end=blend(A,B,off+1/count);
     const [x,y]=rotate((B[0]-A[0])/count,(B[1]-A[1])/count,-v[2]);
     const dp=Math.tan((B[2]-A[2])/count),dq=y-dp*x;
     const o={j,rev,l,k,v,end,dp,dq};
     if(cache.size>16)cache.clear();cache.set(c,o);return o;
   }
   function stroke(o,s,f){
     const {j,v,dp,dq}=o;
     if(s<0n)return transform(j,v);
     if(s>=slots-1n)return transform(j,o.end);
     const z=tree.at(v[3],dp,dq,s);
     const p=z.p+z.dp*f,q=z.q+z.dq*f,x=z.side*v[3];
     const [u,b]=rotate(x,p*x+q,v[2]);
     const a=transform(j,[v[0]+u,v[1]+b,v[2]+Math.atan(p),v[3]]);
     return Object.assign(a,{turn:z.dir,hold:z.hold,side:z.side});
   }
   function pose(i,f=0){
     if(i===top){i--;f=1}
     const c=Number(i>>bits),o=cell(c);
     let u=i&last;
     if(o.rev){u=last-u;f=1-f}
     const s=u>>1n,slide=!(u&1n);
     let r;
     if(slide){
       const a=stroke(o,s-1n,1),b=stroke(o,s,0);
       r={x:a.x+f*(b.x-a.x),y:a.y+f*(b.y-a.y),t:a.t,axis:a.axis,h:o.v[3],j:o.j,
         turn:0,hold:!!b.hold,side:b.side};
     }else r=stroke(o,s,f);
     const mid=transform(o.j,o.v);
     return Object.assign(r,{bx:mid.x,by:mid.y,slide,turn:r.turn??0,cell:c,source:o.k});
   }
   function address(c){return BigInt(c)<<bits}
   // A macro slider cannot name individual strokes. Inside the same
   // 2^-46 fraction of a cell we can choose a real adjacent slide
   // whose phase varies slowly. This stroboscopic selection stays on
   // the specified finite path, without blending across skipped cells.
   function position(f){
     if(f<=0)return [0n,0];if(f>=1)return [N,0];
     const w=f*per,c=Math.floor(w),rev=(Math.floor(c/M)%2)!==0;
     if(w===c)return [address(c),0];
     const r=rev?1-(w-c):w-c;
     const block=BigInt(Math.min(2**46-1,Math.floor(r*2**46)))<<(bits-46n);
     const a=2*Math.PI*(f*40),phase=.5+.5*Math.sin(a);
     const s=BigInt(data.levels.length*2);
     // Innermost primary #0 is on the left and the first jump on the right.
     const off=block+s;
     const pos=address(c)+(rev?last-off:off);
     return [pos,rev?1-phase:phase];
   }
   const progress=(i,f)=>Number(i>>(bits-22n))/2**22/per;
   return {data,n,N,P,C,M,per,bits,width,slots,tree,cell,pose,position,progress,address,
     maxAddr:4*per,cross:true,rev:18};
 }
/* Two actual support segments for each cell. The very first primary starts
   on x=-h, p=q=0. The last primary finishes on x=+h on the final line.
   Keep the last 2h of each unit arm. We draw selected real positions at a
   minimum screen width, under the opaque base. This is not an area mesh. */
function hair(m,j,k,l,sign){
 const A=m.P[k],B=m.P[k+1],count=m.data.cells[k];
 const v=blend(A,B,l/count),h0=v[3];
 let t=v[2],x=v[0]-h0*Math.cos(t),y=v[1]-h0*Math.sin(t);
 if(sign===1){
   const [dx,dy]=rotate((B[0]-A[0])/count,(B[1]-A[1])/count,-t);
   const a=(B[2]-A[2])/count;
   const [u,b]=rotate(h0,dy+(h0-dx)*Math.tan(a),t);
   x=v[0]+u;y=v[1]+b;t+=a;
 }
 const z=transform(j,[x,y,t,h0]),c=sign*Math.cos(z.axis),s=sign*Math.sin(z.axis);
 return {x:z.x+c,y:z.y+s,u:z.x+c*(1-2*h0),v:z.y+s*(1-2*h0),c,s};
}
 return {cross,star,transform,decode,rotate,indexer,TAU,deg,blend,hair,make:d=>d.id==="wfold2"?cross(d):star(d)};
})();
if(typeof module!=='undefined' && module.exports) module.exports=RayModel;

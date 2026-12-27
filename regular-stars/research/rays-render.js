const stage=$('stage'),canvas=$('motion'),ctx=canvas.getContext('2d'),bg=$('backdrop').getContext('2d');
const colors={},shapes=new Map(),routes=new Map();
let zoom=1,cx=0,cy=0,w=0,h=0,ratio=1,unit=1,offsetY=0,painting=0;
const scale=()=>unit*zoom,ox=()=>w/2,oy=()=>h/2+offsetY;
stage.insertAdjacentHTML('beforeend','<div class="zoomhint"><i id="scaleBar"></i><span id="scaleValue"></span></div><output id="scaleNote"></output>');
$('readout').insertAdjacentHTML('beforeend','<span id="tipMsg" hidden></span>');
function palette(){
 const style=getComputedStyle(document.documentElement);
 for(const k of ['bg','arm','orange','fill','line','path','trace','cap','tip'])colors[k]=style.getPropertyValue('--'+k).trim();
}
function line(g,x,y,u,v,col,width){
 g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.strokeStyle=col;g.lineWidth=width/scale();g.stroke();
}
function stroke(g,p,col,width){g.strokeStyle=col;g.lineWidth=width/scale();g.stroke(p)}
function shape(m){
 const d=m.data;
 if(shapes.has(d.id))return shapes.get(d.id);
 const p=new Path2D();let poly;
 let l=Infinity,r=-Infinity,b=Infinity,t=-Infinity;
 function include(x,y){
   l=Math.min(l,x);r=Math.max(r,x);b=Math.min(b,y);t=Math.max(t,y);
 }
 RayModel.decode(d.mesh,a=>{
   p.moveTo(a[0],a[1]);include(a[0],a[1]);
   for(let j=2;j<a.length;j+=2){p.lineTo(a[j],a[j+1]);include(a[j],a[j+1])}
   p.closePath();poly=a;
 });
 if(m.cross)for(let j=0;j<10;j++)for(const v of m.P){
   const a=RayModel.transform(j,v);
   for(const k of [-1,1])include(a.x+k*(1+a.h)*Math.cos(a.axis),a.y+k*(1+a.h)*Math.sin(a.axis));
 }
 const z={p,poly,x:(r+l)/2,y:(b+t)/2,dx:r-l+.012,dy:t-b+.012};
 shapes.set(d.id,z);return z;
}
function makeRoute(m){
 const key=m.data.id;
 if(routes.has(key))return routes.get(key);
 const p=new Path2D(),samples=[];
 if(m.cross){
   for(let j=0;j<10;j++){
     for(let k=0;k<m.P.length;k++){
       const z=RayModel.transform(j,m.P[j%2?m.P.length-1-k:k]);
       samples.push([z.x,z.y]);
     }
   }
 }else{
   for(let k=0n;k<=m.N;k++){
     const v=m.pose(k,0);samples.push([v.x,v.y]);
   }
 }
 samples.forEach(([x,y],i)=>{if(i)p.lineTo(x,y);else p.moveTo(x,y)});
 const result={p,samples};routes.set(key,result);return result;
}
const {hair}=RayModel;
function drawHairs(m){
 const z=scale(),dx=(w/2+5)/z,dy=(h/2+Math.abs(offsetY)+5)/z;
 const path=new Path2D(),seen=new Set();
 const pitch=(w<500?2.3:2.75)/z;
 function mark(a){
   // Pick a representative near the viewport, even when the tip itself
   // is far off-screen at 1024x. Keep separated lines legible.
   const rx=a.x-cx,ry=a.y-cy;
   const u=clamp(rx*a.c+ry*a.s,0,(a.x-a.u)*a.c+(a.y-a.v)*a.s);
   const qx=rx-a.c*u,qy=ry-a.s*u;
   if(Math.abs(qx)>dx+pitch||Math.abs(qy)>dy+pitch)return;
   const key=Math.round(qx/pitch)+','+Math.round(qy/pitch)+','+Math.round(Math.atan2(a.s,a.c)*13);
   if(seen.has(key))return;
   seen.add(key);path.moveTo(a.x,a.y);path.lineTo(a.u,a.v);
 }
 for(let j=0;j<10;j++)for(const side of [-1,1])for(let k=0;k<m.data.cells.length;k++){
   const count=m.data.cells[k];
   if(Math.max(m.P[k][3],m.P[k+1][3])*z<.08)continue;
   const ab=Math.abs(m.P[k+1][2]-m.P[k][2]),dh=Math.abs(m.P[k+1][3]-m.P[k][3]);
   function clip(i,r,a,b){
     const d=(r-i)/count,pad=(.25*ab*ab+.3*ab*dh)*d*d+2e-12+1/z;
     if(Math.min(a.x,a.u,b.x,b.u)>cx+dx+pad||Math.max(a.x,a.u,b.x,b.u)<cx-dx-pad||
        Math.min(a.y,a.v,b.y,b.v)>cy+dy+pad||Math.max(a.y,a.v,b.y,b.v)<cy-dy-pad)return;
     const nx=-a.s,ny=a.c,q=(a.x-cx)*nx+(a.y-cy)*ny,e=dx*Math.abs(nx)+dy*Math.abs(ny)+pad;
     const w1=(b.x-cx)*nx+(b.y-cy)*ny,w2=(b.u-cx)*nx+(b.v-cy)*ny;
     if(Math.min(q,w1,w2)>e||Math.max(q,w1,w2)<-e)return;
     if(r-i>1&&Math.max(Math.abs(w1-q),Math.abs(w2-q),pad-1/z)>pitch*1.4){
        const h=(i+r)>>1,v=hair(m,j,k,h,side);
        clip(i,h,a,v);clip(h,r,v,b);
     }else{mark(a);mark(b)}
   }
   clip(0,count-1,hair(m,j,k,0,side),hair(m,j,k,count-1,side));
 }
 bg.globalAlpha=.77;bg.lineCap='butt';stroke(bg,path,colors.tip,w<500?.90:1.08);bg.globalAlpha=1;bg.lineCap='round';
}
function layout(){
 const q=shape(motion);
 offsetY=w<550?15:7;
 unit=Math.max(1,Math.min((w-28)/q.dx,(h-(w<550?80:64))/q.dy));
 if(zoom===1){cx=q.x;cy=q.y}
}
function dimensions(){
 const r=stage.getBoundingClientRect();
 w=r.width;h=r.height;ratio=clamp(window.devicePixelRatio||1,1,3);
 for(const c of [canvas,$('backdrop')]){
   c.width=Math.max(1,Math.round(w*ratio));c.height=Math.max(1,Math.round(h*ratio));
 }
 layout();repaint();
}
function clear(g){
 g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,g.canvas.width,g.canvas.height);
 const s=scale();
 g.setTransform(ratio*s,0,0,-ratio*s,ratio*(ox()-cx*s),ratio*(oy()+cy*s));
 g.lineJoin='round';g.lineCap='round';g.globalAlpha=1;
}
function drawScale(){
 const z=scale(),a=68/z,p=Math.pow(10,Math.floor(Math.log10(a))),v=p*(a/p>=5?5:a/p>=2?2:1);
 $('scaleBar').style.width=(v*z).toFixed(2)+'px';
 setText('scaleValue',String(Number(v.toPrecision(4))));
 setText('zoom',String(Math.round(zoom*100)/100)+'×');
}
function repaint(){
 if(!motion||!w)return;
 clear(bg);syncLegend();
 const base=shape(motion);
 if(motion.cross&&$('tips').checked)drawHairs(motion);
 bg.fillStyle=colors.fill;bg.fill(base.p);
 if($('outline').checked)stroke(bg,base.p,colors.line,zoom>2?1.13:1.02);
 if($('trace').checked){
   bg.globalAlpha=.81;stroke(bg,makeRoute(motion).p,colors.path,1.13);bg.globalAlpha=1;
 }
 drawScale();draw();
}
function paintSoon(){
 if(painting)return;
 painting=requestAnimationFrame(()=>{painting=0;repaint()});
}
function drawTrace(p){
 const g=ctx,r=new Path2D();
 if(motion.cross){
   const v=motion.cell(p.cell);
   const a=RayModel.transform(v.j,v.v);
   const x=a.h*Math.cos(a.axis),y=a.h*Math.sin(a.axis);
   line(ctx,a.x-x,a.y-y,a.x+x,a.y+y,colors.trace,1.7);
 }else{
   const d=makeRoute(motion).samples;
   const n=Number(idx===endIndex()?motion.N:idx%motion.N);
   r.moveTo(d[0][0],d[0][1]);
   for(let i=1;i<=n;i++)r.lineTo(d[i][0],d[i][1]);
   r.lineTo(p.x,p.y);stroke(g,r,colors.trace,1.5);
 }
}
function dot(x,y,sz,c,inner=colors.bg){
 ctx.beginPath();ctx.arc(x,y,sz/scale(),0,TAU);
 ctx.fillStyle=inner;ctx.fill();ctx.lineWidth=1.65/scale();ctx.strokeStyle=c;ctx.stroke();
}
function exposed(p,poly){
 const c=Math.cos(p.axis),s=Math.sin(p.axis),hits=[],out=[];
 let x=poly.at(-2)-p.x,y=poly.at(-1)-p.y,k=x*c+y*s,l=y*c-x*s;
 for(let j=0;j<poly.length;j+=2){
   x=poly[j]-p.x;y=poly[j+1]-p.y;
   const u=x*c+y*s,v=y*c-x*s;
   if((v>0)!==(l>0))hits.push(k+(u-k)*l/(l-v));
   k=u;l=v;
 }
 hits.sort((x,y)=>x-y);
 let last=-1,inside=false;
 for(const v of [...hits,Infinity]){
   if(v<=-1){inside=!inside;continue}
   const stop=Math.min(1,v);
   if(!inside&&stop-last>1e-8)out.push([last,stop]);
   if(v>=1)break;last=v;inside=!inside;
 }
 return out;
}
function highlight(p,q){
 const c=Math.cos(p.axis),s=Math.sin(p.axis);
 let total=0;
 for(const [a,b] of exposed(p,shape(motion).poly)){
   total+=b-a;
   ctx.globalAlpha=.38;
   line(ctx,p.x+c*a,p.y+s*a,p.x+c*b,p.y+s*b,colors.tip,q+5);
   ctx.globalAlpha=.97;
   line(ctx,p.x+c*a,p.y+s*a,p.x+c*b,p.y+s*b,colors.tip,q+2.5);
   ctx.globalAlpha=1;
 }
 return total;
}
function drawArms(p,q){
 const x=p.x,y=p.y;
 ctx.lineCap='butt';
 if(motion.solid){
   const a=p.t+motion.phase,shape=new Path2D();
   for(let k=0;k<motion.n;k++){
     const u=a+TAU*k/motion.n;
     if(k===0)shape.moveTo(x+Math.cos(u),y+Math.sin(u));
     else shape.lineTo(x+Math.cos(u),y+Math.sin(u));
   }
   shape.closePath();
   ctx.globalAlpha=.18;ctx.fillStyle=colors.orange;ctx.fill(shape);ctx.globalAlpha=1;
   stroke(ctx,shape,colors.arm,q*.8);
   line(ctx,x,y,x+Math.cos(a),y+Math.sin(a),colors.orange,q);
   dot(x,y,q+.72,colors.arm);return;
 }
 for(let k=motion.n-1;k>=0;k--){
   const a=p.t+TAU*k/motion.n;
   line(ctx,x,y,x+Math.cos(a),y+Math.sin(a),k===0?colors.orange:colors.arm,k===0?q+.25:q);
 }
 dot(x,y,q+.72,colors.arm);
}
function draw(){
 if(!motion||!w)return;
 const done=idx===endIndex()&&sub===0;
 const p=done?motion.pose(idx-1n,1):motion.pose(idx,sub);
 clear(ctx);
 const q=zoom>3?1.9:w<500?2.35:2.85;
 const drawTips=motion.cross&&$('tips').checked,arms=$('rays').checked;
 show('tipMsg',drawTips);
 if(drawTips){
   const length=highlight(p,arms?q:0);
   setText('tipMsg',both('当前伸出总长 ≈ ','Exposed length ≈ ')+length.toFixed(5));
 }
 if($('trace').checked)drawTrace(p);
 if(arms)drawArms(p,q);
 const fp=progress(),angle=p.t/deg,sText=(Math.abs(angle)<.00000005?0:angle).toFixed(7)+'°';
 const state=done?'end':local&&idx===high?'localEnd':p.hold?'stay':p.slide?'flat':motion.cross?(p.turn<0?'tinyNeg':'tinyPos'):p.turn===0?'flat':p.turn<0?'neg':'pos';
 const r=single?loopNo:Math.min(motion.n-1,Math.floor(p.cell/motion.per));
 $('direction').classList.toggle('rev',state==='neg'||state==='tinyNeg');
 setText('direction',t(state)+' · '+t('angle'));
 setText('angle',sText);setText('progressValue',(100*fp).toFixed(3)+'%');slider.value=String(fp);
 slider.setAttribute('aria-valuetext',$('progressValue').textContent+' · '+sText);
 setText('loop',both('第 '+(r+1)+' / '+motion.n+' 环','Loop '+(r+1)+' / '+motion.n)+' · '+(single?angleLabel(motion.n):'360°'));
 const addr=p.cell+1;
 setText('indexText',t(motion.cross?'cell':'step')+' '+fmt(addr));
 $('jumpLabel').title=t('goSegment')+' · '+fmt(addr);
 setText('segSub',motion.cross?t(state):both('段内 ','Within ')+((done?1:sub)*100).toFixed(1)+'%');
 setText('scaleNote',motion.cross?(local?both('逐段慢放','Consecutive moves'):both('全局抽样','Sampled overview')):'');
 show('scaleNote',motion.cross);
 if(local){
   const u=(Number(idx-low)+sub)/Number(high-low);
   $('local').value=String(clamp(u,0,1));
   setText('localValue',(Number(idx-low)+sub).toFixed(2)+' / '+String(high-low));
 }
 if(!playing)playLabel();
}
function fit(){zoom=1;layout();repaint()}
function zoomTo(target,x=ox(),y=oy(),oldX=x,oldY=y){
 const a=scale();zoom=clamp(target,1,1024);
 cx+=(oldX-ox())/a-(x-ox())/scale();cy-=(oldY-oy())/a-(y-oy())/scale();
 if(zoom===1&&a>scale())layout();
 paintSoon();
}

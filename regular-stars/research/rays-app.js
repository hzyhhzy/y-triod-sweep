function getMotion(n){
 if(!memo.has(n))memo.set(n,RayModel.make(DATA.find(d=>d.kind==="solid"?d.id===n:d.n===n)));
 return memo.get(n);
}
const startIndex=()=>single?BigInt(loopNo)*motion.N:0n;
const endIndex=()=>BigInt(single?loopNo+1:motion.n)*motion.N;
function loopAt(i){return Math.min(motion.n-1,Math.floor(Number(i>>motion.bits)/motion.per))}
function progress(){
 if(idx>=endIndex())return 1;
 const i=idx-startIndex();
 return clamp(motion.progress(i,sub)/(single?1:motion.n),0,1);
}
function setIndex(i,f=0){
 if(f>=1||f<0){let k=Math.floor(f);i+=BigInt(k);f-=k}
 if(i>=endIndex()){idx=endIndex();sub=0}
 else if(i<startIndex()){idx=startIndex();sub=0}
 else{idx=i;sub=f}
}
function goTo(v){
 v=clamp(v,0,1);
 if(v>=1){setIndex(endIndex());return}
 const f=v*(single?1:motion.n),j=Math.floor(f),[k,t]=motion.position(f-j);
 setIndex(startIndex()+BigInt(j)*motion.N+k,t);
}
function toLocal(f){
 const m=Number(high-low),u=clamp(f,0,1)*m;
 setIndex(low+BigInt(Math.floor(u)),u-Math.floor(u));
}
function localLabels(){
 $('micro').setAttribute('aria-pressed',String(local));show('localArea',local);
 setText('microLabel',t(local?'localOff':'localOn'));
 if(local)setText('localNotice',both('附近 '+String(high-low)+' 段 · 局部慢放','Local window · '+String(high-low)+' intervals'));
}
function localWindow(on,lead=null){
 local=on;
 if(on){
   let n=motion.cross?36n:12n;
   if(n>endIndex()-startIndex())n=endIndex()-startIndex();
   low=idx-(lead??n/2n);
   if(low<startIndex())low=startIndex();
   high=low+n;
   if(high>endIndex()){high=endIndex();low=high-n}
 }
 localLabels();
}
function atEnd(){return idx>=(local?high:endIndex())&&sub>=0}
function playLabel(){
 setText('playText',t(playing?'pause':atEnd()?'replay':'play'));
 $('playIcon').setAttribute('d',playing?'M4 3H8V17H4ZM12 3H16V17H12Z':'M4 2L18 10L4 18Z');
 $('play').setAttribute('aria-pressed',String(playing));
}
function stop(){playing=false;cancelAnimationFrame(raf);playLabel()}
function frame(now){
 if(!playing)return;
 const dt=clamp(now-last,0,80)*Number($('speed').value);last=now;
 if(local){
   setIndex(idx,sub+dt/(motion.cross?305:690));
   if(idx>=high)setIndex(high);
 }else goTo(progress()+dt/(single?24000:24000*motion.n));
 draw();
 if(atEnd())stop();else raf=requestAnimationFrame(frame);
}
function togglePlay(){
 if(playing){stop();return}
 if(atEnd())setIndex(local?low:startIndex());
 playing=true;last=performance.now();playLabel();draw();raf=requestAnimationFrame(frame);
}
function changeMode(){
 const next=$('single').checked;
 if(next===single)return;
 if(next)loopNo=loopAt(idx);
 single=next;
 if(local&&(idx<low||low<startIndex()||high>endIndex()))localWindow(true);
 draw();
}
function selectMotion(n){
 if(mode===n)return;
 stop();
 const p=progress();
 mode=n;motion=getMotion(n);loopNo=0;zoom=1;localWindow(false);seek(false);
 goTo(p);syncLabels();layout();repaint();
}
function step(dir,fine=false){
 stop();
 if(fine)setIndex(idx,sub+dir*.05);
 else if(dir<0)setIndex(sub>1e-9?idx:idx-1n);
 else setIndex(idx+1n);
 if(local&&(idx<low||idx>high||idx===high&&sub>0))localWindow(true);
 draw();
}
function go(p){stop();localWindow(false);goTo(p);draw()}
function focus(where){
 stop();seek(false);
 const m=motion,loop=single?loopNo:loopAt(idx),base=BigInt(loop)*m.N;
 if(where==='center'){
   const p=m.pose(idx,sub);zoom=m.cross?7.5:5.5;
   cx=m.cross?p.bx:p.x;cy=m.cross?p.by:p.y;
   localWindow(true,3n);
 }else if(m.cross){
   const k=where==='left'?9:where==='right'?24:18;
   const s=where==='right'?1:-1;
   const start=m.address(m.C[k])+BigInt(2*m.data.levels.length);
   setIndex(base+start+BigInt(s));
   const p=m.pose(idx,0);
   if(where==='reversal'){zoom=7;cx=p.bx;cy=p.by}
   else{
     const r=.942;
     zoom=12;cx=p.x+s*r*Math.cos(p.axis);cy=p.y+s*r*Math.sin(p.axis);
   }
   localWindow(true,3n);
 }else if(where==='reversal'){
   setIndex(base+(m.back===0?m.N/2n:BigInt(m.rev)));
   const p=m.pose(idx,0);zoom=5.5;cx=p.x;cy=p.y;localWindow(true,3n);
 }else{
   const sign=where==='left'?-1:1;
   let best=-Infinity,choice;
   for(let i=0n;i<m.N;i++){
     const p=m.pose(base+i,0);
     for(let j=0;j<m.n;j++){
       const a=p.t+(m.phase||0)+TAU*j/m.n;
       const score=sign*(p.x+Math.cos(a));
       if(score>best){best=score;choice={i,a,p}}
     }
   }
   setIndex(base+choice.i);
   const {p,a}=choice;
   zoom=13;cx=p.x+.965*Math.cos(a);cy=p.y+.965*Math.sin(a);
   localWindow(true,3n);
 }
 repaint();
}
function addressHint(bad=false){
 $('address').setAttribute('aria-invalid',String(bad));
 setText('seekHint',(bad?t('invalid')+' ':'')+'1 … '+fmt(motion.maxAddr));
}
function seek(on){
 show('seekBox',on);$('jumpLabel').setAttribute('aria-expanded',String(on));
 if(on){
   stop();addressHint();$('address').value=String(motion.pose(idx===endIndex()?idx-1n:idx,sub).cell+1);
   $('address').focus();$('address').select();
 }
}
$('seekBox').addEventListener('submit',e=>{
 e.preventDefault();
 const raw=$('address').value.replace(/[,\s]/g,'');
 if(!/^\d{1,12}$/.test(raw)){addressHint(true);return}
 const n=Number(raw);
 if(n<1||n>motion.maxAddr){addressHint(true);return}
 const i=motion.address(n-1);
 stop();loopNo=loopAt(i);
 if(motion.cross){
   const v=motion.cell(n-1),s=BigInt(2*motion.data.levels.length);
   setIndex(i+(v.rev?motion.width-1n-s:s));
 }else setIndex(i);
 localWindow(true,3n);seek(false);draw();
});
function exportMotion(){
 const d=motion.data,{mesh,...params}=d;
 const obj={...(motion.solid?{sides:motion.n,circumradius:1,coordinateScale:1}:{arms:motion.n,armLength:1,coordinateScale:1e15}),source:d.candidate,
   note:'Motion parameters only. The covering polygon and certificate checker are separate. The model samples floating point poses from the mathematical definitions.',
   parameters:params,
   convention:motion.solid?
     'Rows [x,y,f] use unscaled doubles. Follow the same sector interpolation as the stars. Add phase (radians) to the orientation for the first vertex. Include all polygon interiors. Area is numerical.':motion.cross?
     'Rows [x,y,f,h] / 1e15. Angle = 9 f degrees. The last centre is rotated clockwise by 36 degrees. Each interval splits into cells as specified. Use the indicated finite dyadic recursion in each cell. A reflected, time-reversed half completes the sector. Five sectors per loop, four loops.':
     'Rows [x,y,f] / 1e15. Let D = 360 / (n (n+1)) degrees, angle = f D. Append the first centre rotated clockwise by 360 / (n+1) degrees at angle D. Interpolate centre and angle linearly. Repeat n+1 sectors with the same clockwise centre rotation and advance D, then repeat n loops.',
   usage:'const m = RayModel.make(parameters); const [i,f] = m.position(loopFraction); const pose = m.pose(i,f); // t in radians',
   modelSource:document.getElementsByTagName('script')[1].textContent};
 const a=document.createElement('a');
 const url=URL.createObjectURL(new Blob([JSON.stringify(obj,null,1)],{type:'application/json'}));
 a.href=url;a.download='sweep-'+d.id+'.json';document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(url),5000);
}
function bind(id,f){$(id).addEventListener('click',f)}
bind('lang',()=>{lang=1-lang;textUI();dimensions()});
bind('play',togglePlay);bind('prev',()=>step(-1));bind('next',()=>step(1));bind('rewind',()=>go(0));
bind('micro',()=>{stop();localWindow(!local);draw()});
bind('jumpLabel',()=>seek($('seekBox').hidden));bind('export',exportMotion);
bind('more',()=>{$('guide').open=true});
bind('minus',()=>zoomTo(zoom/2));bind('plus',()=>zoomTo(zoom*2));bind('fit',fit);bind('home',fit);
for(const id of ['left','right','center','reversal'])bind(id,()=>focus(id));
for(const id of ['rays','trace','tips','outline'])$(id).addEventListener('change',repaint);
versions.forEach(el=>el.addEventListener('click',()=>selectMotion(el.classList.contains("solid")?el.dataset.n:Number(el.dataset.n))));
$('single').addEventListener('change',changeMode);
slider.addEventListener('input',()=>go(Number(slider.value)));
$('local').addEventListener('input',()=>{stop();toLocal(Number($('local').value));draw()});
slider.addEventListener('pointerdown',stop);$('local').addEventListener('pointerdown',stop);
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.target.tagName==='SELECT')return;
 if(e.key==='Escape'){seek(false);$('jumpLabel').focus();return}
 if(e.target===$('address'))return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault();step(e.key==='ArrowLeft'?-1:1,e.shiftKey);
 }else if(e.code==='Space'&&!e.target.matches('button,input[type=checkbox],summary')){
    e.preventDefault();if(!e.repeat)togglePlay();
 }else if(e.key==='0')fit();
 else if(/^[3-8]$/.test(e.key))selectMotion(Number(e.key));
 else if(e.key.toLowerCase()==='l'){stop();localWindow(!local);draw()}
 else if(e.target===slider&&['Home','End'].includes(e.key)){e.preventDefault();go(e.key==='End'?1:0)}
});
__POINTERS__
window.addEventListener('resize',dimensions);
new ResizeObserver(dimensions).observe(stage);
matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>{palette();repaint()});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
motion=getMotion(mode);$('single').checked=true;
palette();textUI();dimensions();

const pointers=new Map();
function locationOf(e){
 const r=canvas.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top];
}
function pair(){
 const [[x,y],[u,v]]=[...pointers.values()];
 return [(x+u)/2,(y+v)/2,Math.max(1,Math.hypot(x-u,y-v))];
}
canvas.addEventListener("wheel",e=>{
 e.preventDefault();
 const [x,y]=locationOf(e);
 zoomTo(zoom*Math.exp(-clamp(e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?h:1)*.0026,-1.2,1.2)),x,y);
},{passive:false});
canvas.addEventListener("pointerdown",e=>{
 if(e.button!==0)return;
 canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,locationOf(e));
});
canvas.addEventListener("pointermove",e=>{
 if(!pointers.has(e.pointerId))return;
 const before=pointers.size>1?pair():pointers.get(e.pointerId);
 pointers.set(e.pointerId,locationOf(e));
 const after=pointers.size>1?pair():pointers.get(e.pointerId);
 zoomTo(zoom*(after.length===3?after[2]/before[2]:1),after[0],after[1],before[0],before[1]);
});
for(const k of ["pointerup","pointercancel","lostpointercapture"])canvas.addEventListener(k,e=>pointers.delete(e.pointerId));
canvas.addEventListener("dblclick",fit);

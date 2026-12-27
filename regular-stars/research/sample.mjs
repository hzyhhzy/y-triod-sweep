/** Sample the player's motion without a browser. Run with Node 20 or later. */
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import RayModel from './rays-model.js';

const args=process.argv.slice(2);
const file=args.includes('--player')?args[args.indexOf('--player')+1]:
    fileURLToPath(new URL('../rotation-player.html',import.meta.url));
const html=fs.readFileSync(file,'utf8');
const data=JSON.parse(html.match(/<script type="application\/json" id="rays-data">(.*?)<\/script>/s)[1]);
const key=d=>d.kind==='solid'?d.id:String(d.n);

function sample(m,u,full){
  if(!Number.isFinite(u)||u<0||u>1) throw Error('Progress out of range');
  const q=u*(full?m.n:1), j=Math.min(full?m.n-1:0,Math.floor(q));
  const [i,f]=m.position(q-j);
  const p=m.pose(i+BigInt(j)*m.N,f);
  return [p.x,p.y,p.t];
}

function geometry(d){
  const m=RayModel.make(d), polygons=[], hairs=[], midline=[];
  RayModel.decode(d.mesh,line=>{
    const outer=[];
    for(let j=0;j<line.length;j+=2)outer.push([line[j],line[j+1]]);
    outer.push(outer[0]); polygons.push({outer,holes:[]});
  });
  let x0=Infinity,y0=Infinity,x1=-Infinity,y1=-Infinity;
  function include(x,y){
    x0=Math.min(x0,x); x1=Math.max(x1,x); y0=Math.min(y0,y); y1=Math.max(y1,y);
  }
  for(const p of polygons) for(const v of p.outer)include(...v);
  if(m.cross){
    const selected=[];
    for(let j=0;j<10;j++){
      for(let k=0;k<d.cells.length;k++){
        for(let i=0;i<5;i++)for(const sign of [-1,1]){
          const l=Math.floor(i*(d.cells[k]-1)/4);
          const {x,y,u,v}=RayModel.hair(m,j,k,l,sign);
          include(x,y);
          if(selected.some(([a,b])=>Math.hypot(x-a,y-b)<.013)) continue;
          selected.push([x,y]);hairs.push([[x,y],[u,v]]);
        }
      }
    }
    // Evenly spaced macro cell anchors, not an interpolation of the tip sweeps.
    for(let i=0;i<2400;i++){
      const o=m.cell(Math.floor(i*m.per/2400)), p=RayModel.transform(o.j,o.rev?o.end:o.v);
      midline.push([p.x,p.y]);
    }
    midline.push(midline[0]);
    x0-=.01;y0-=.01;x1+=.01;y1+=.01;
  }
  const {path,mesh,...meta}=d;
  return {...meta,polygons,hairs,midline,bounds:[x0,y0,x1,y1],
    base:m.P.slice(0,-1).map(p=>p.slice(0,2)),
    fractions:m.cross?[]:[...path.map(a=>a[2]/(m.solid?1:1e15)),1],
    vertexPhase:m.phase||0,symmetry:d.n+1,backtracking:m.cross||m.back>0};
}

if(args[0]==='--geometry'){
  process.stdout.write(JSON.stringify(Object.fromEntries(data.map(d=>[key(d),geometry(d)]))));
}else{
  const d=data.find(d=>key(d)===args[0]), count=Number(args[1]??240);
  if(!d || (!args.includes('--batch') && !(Number.isSafeInteger(count)&&count>0))){
    console.error('Usage: node sample.mjs <3..8|triangle|square> [intervals] [--full]');
    process.exit(2);
  }
  const m=RayModel.make(d), full=args.includes('--full');
  if(args.includes('--batch')){
    const positions=JSON.parse(fs.readFileSync(0,'utf8'));
    process.stdout.write(JSON.stringify(positions.map(u=>sample(m,u,full))));
  }else{
    console.log('progress,x,y,lifted_angle_rad,first_arm_or_vertex_rad');
    for(let i=0;i<=count;i++){
      const u=i/count,[x,y,t]=sample(m,u,full);
      console.log([u,x,y,t,t+(m.phase||0)].join(','));
    }
  }
}

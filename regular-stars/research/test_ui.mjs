/** Run the actual embedded controls with an in-memory canvas and DOM. */
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';

const html=fs.readFileSync(new URL('../rotation-player.html',import.meta.url),'utf8');
const scripts=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(r=>r[1]);
assert.equal(scripts.length,3);
assert(!/<script\s+src=|\bfetch\s*\(/i.test(html));
const ids=new Map(), elements=[];
const noop=()=>{};
function scan(markup){
  for(const [tag] of markup.matchAll(/<[a-z][^>]*>/gi)){
    const get=name=>tag.match(new RegExp('\\b'+name+'="([^"]*)"'))?.[1];
    const handlers={}, kids={b:{textContent:''},span:{}};
    const el={
      id:get('id'), style:{}, checked:/\bchecked\b/.test(tag), hidden:/\bhidden\b/.test(tag),
      dataset:{n:get('data-n'),a:get('data-a'),i:get('data-i')},
      classList:{contains:k=>get('class')?.split(' ').includes(k),toggle:noop},
      querySelector:k=>kids[k], value:get('value')||'1', insertAdjacentHTML:(_,s)=>scan(s),
      addEventListener:(k,f)=>handlers[k]=f, dispatch:(k='click',ev={})=>handlers[k](ev),
      setAttribute(k,v){this[k]=v}, focus:noop, select:noop,
      getBoundingClientRect:()=>({width:800,height:600,left:0,top:0}),
      getContext:()=>new Proxy({canvas:el},{get:(obj,k)=>obj[k]??noop})
    };
    if(el.id) ids.set(el.id,el);
    elements.push(el);
  }
}
scan(html.slice(0,html.indexOf(scripts[0])));
const get=id=>{assert(ids.has(id),id);return ids.get(id)};
get('rays-data').textContent=scripts[0];
const document={getElementById:get, documentElement:{}, addEventListener:noop,
  querySelectorAll:k=>elements.filter(e=>k==='.variant'?e.classList.contains('variant'):e.dataset[k.at(-2)])};
const context=vm.createContext({document,window:{addEventListener:noop},performance,atob,console,
  matchMedia:()=>({addEventListener:noop}),ResizeObserver:class{observe(){}},
  Path2D:class{moveTo(){} lineTo(){} closePath(){}}, getComputedStyle:()=>({getPropertyValue:()=>''}),
  requestAnimationFrame:()=>1,cancelAnimationFrame:noop});
const run=s=>vm.runInContext(s,context);
scripts.slice(1).forEach(run);
assert.equal(document.documentElement.lang,'en');
assert.match(get('tipMsg').textContent,/0\.13986/);
const buttons=document.querySelectorAll('.variant');
assert.equal(buttons.length,8);
for(const b of buttons){
  b.dispatch();
  const n=run('motion.n');
  assert.equal(String(run('mode')),b.dataset.n);
  assert.equal(get('intervalRow').hidden,!!run('motion.solid'));
  run('go(.37)');
  const state=run('[idx,sub]');
  get('single').checked=false;get('single').dispatch('change');
  assert.deepEqual(run('[idx,sub]'),state);
  assert(Math.abs(run('progress()')-.37/n)<1e-7);
  run('go(1)');
  assert.equal(get('angle').textContent,'360.0000000°');
  get('single').checked=true;get('single').dispatch('change');
  assert.equal(get('angle').textContent,'360.0000000°');
  run("go(0);focus('reversal');step(1);step(-1);zoomTo(4096)");
  assert.equal(run('zoom'),1024);
  run('fit();go(0)');
  get('play').dispatch();assert.equal(run('playing'),true);
  run('frame(last+40)');get('play').dispatch();
  assert(run('progress()')>0);
  get('rewind').dispatch();assert.equal(run('progress()'),0);
  get('lang').dispatch();assert.equal(document.documentElement.lang,'zh-CN');
  get('lang').dispatch();assert.equal(document.documentElement.lang,'en');
}
console.log('Eight choices, tips, language switches, slider modes, full turns, local steps and zoom OK.');

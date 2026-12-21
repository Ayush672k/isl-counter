import {init} from './rig.mjs';
const crop={YES:[.44,.605,.595],NO:[.405,.594,.638],TOMORROW:[.412,.55,.602],
  PLEASE:[.47,.55,.762],THANK_YOU:[.49,.535,.747],WAIT:[.374,.634,.727],HELP:[.515,.623,.717],
  TODAY:[.437,.655,.48],TEACHER:[.46,.59,.73],WHERE:[.46,.579,.835],WHICH:[.403,.543,.657],WHY:[.37,.58,.714]};
export function framing(key,j,hands){
  if(!hands||!crop[key])return [0,0,1];
  const q=Math.min(1,Math.min(j,48-j)/14);const e=q*q*(3-2*q);
  const z=1-.06*e;
  return [.02*e,.03*e,z];
}
let engine;
export function clips(key){return engine.then(r=>r?.rig.get(key)||null)}
export function stage(canvas){
 const paper=document.getElementById('paper'),flat=paper.getContext('2d');
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 let last=null,yaw=0,offset=0,down=null,lastIdle=0,renderer=null,dirty=true;
 const draw=(clock=performance.now())=>{
  if(!renderer||!last)return;
  const {key,list,t,hands}=last,still=reduce.matches||document.hidden||!!document.querySelector('dialog[open]');
  if(key.startsWith('@'))return;
  if(renderer.fallback){renderer.draw(list,t,hands);return}
  const track=list||renderer.rig.get('TOMORROW');
  const scale=hands?.58:1;
  renderer.draw(track,list?t:0,framing(key,t*48,hands),yaw*scale,clock*.001,still);
  canvas.dataset.angle=(yaw*scale).toFixed(3);dirty=false;
 };
 async function open(){
  try{
   renderer=await init(canvas);canvas.dataset.engine='webgl2';canvas.dataset.triangles=renderer.triangles;
  }catch(error){
   console.warn('3D guide:',String(error));
   const [{portrait,hands},data]=await Promise.all([import('./avatar.mjs'),fetch('/talk/motion.json').then(r=>r.json())]);
   paper.width=960;paper.height=760;const full=portrait(paper),close=hands(paper);canvas.dataset.engine='illustration';
   renderer={fallback:true,rig:new Map(Object.entries(data)),draw:(list,t,zoom)=>{paper.hidden=false;(zoom?close:full)(list||undefined,t)}};
  }
  if(last)draw();return renderer;
 }
 engine=open().catch(e=>{console.warn('Guide unavailable',e);return null});
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();renderer=null});
 canvas.addEventListener('webglcontextrestored',()=>{engine=open()});
 let lastTick=0;
 const idle=now=>{
  const dt=Math.min(.12,(now-lastTick)*.001);lastTick=now;
  if(!document.hidden&&renderer&&!renderer.fallback&&last&&!last.key.startsWith('@')&&!document.querySelector('dialog[open]')){
   if(Math.abs(yaw-offset)>.0002){yaw+=reduce.matches?offset-yaw:(offset-yaw)*(1-Math.exp(-dt*17));dirty=true}
   if(dirty||(!reduce.matches&&now-lastIdle>66)){lastIdle=now;draw(now)}
  }
  requestAnimationFrame(idle);
 };requestAnimationFrame(idle);
 canvas.addEventListener('pointerdown',e=>{if(!e.isPrimary||e.button!==0)return;down={x:e.clientX,y:e.clientY,yaw:offset};canvas.setPointerCapture(e.pointerId)});
 canvas.addEventListener('pointermove',e=>{
  if(!down||!e.isPrimary||!renderer||renderer.fallback)return;
  const dx=e.clientX-down.x;if(Math.abs(dx)<4)return;
  offset=Math.max(-.53,Math.min(.53,down.yaw+dx*1.55/canvas.clientWidth));dirty=true;
 });
 canvas.addEventListener('pointerup',e=>{
  if(!down||!e.isPrimary)return;
  if(Math.hypot(e.clientX-down.x,e.clientY-down.y)<6)canvas.dispatchEvent(new Event('signaction'));
  down=null;
 });
 canvas.addEventListener('pointercancel',()=>{down=null});
 const face=()=>{offset=0;dirty=true};canvas.addEventListener('dblclick',face);
 canvas.addEventListener('keydown',e=>{if(e.key==='Home'){e.preventDefault();face()}});
 return (key='',list=null,t=0,hands=false)=>{
  last={key,list,t,hands};const card=key.startsWith('@');paper.hidden=!card&&!renderer?.fallback;
  if(card){picture(flat,key);canvas.dataset.frame='picture';return}
  draw();lastIdle=performance.now();canvas.dataset.frame=list?`${key}:${Math.round(t*48)}`:'poster';
 };
}
function picture(c,k){
  c.save();c.setTransform(c.canvas.width/896,0,0,c.canvas.height/896,0,0);c.fillStyle='#163745';c.fillRect(0,0,896,896);c.translate(448,435);c.rotate(-.085);
  const card=k==='@card';c.fillStyle='#fff9ed';c.beginPath();c.roundRect(card?-242:-165,card?-153:-216,card?484:330,card?306:432,19);c.fill();
  c.fillStyle='#ed572e';if(card){c.beginPath();c.arc(-126,-24,46,0,Math.PI*2);c.fill();c.beginPath();c.arc(-126,94,78,Math.PI,2*Math.PI);c.fill()}else c.fillRect(-115,-155,95,32);
  c.fillStyle='#1b4451';for(let i=0;i<(card?3:5);i++)c.fillRect(card?-13:-115,(card?-55:-75)+i*48,i===2?115:192,13);c.restore();
}
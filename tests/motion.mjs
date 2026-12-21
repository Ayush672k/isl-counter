import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as avatar from '../app/conversation/avatar.mjs';
const cues=JSON.parse(readFileSync(new URL('../build/conversation/motion.json',import.meta.url)));
assert.equal(typeof avatar.poseAt,'function','animation needs a continuous timeline');
const {poseAt}=avatar;
const rest=poseAt(null,0);
const jump=(a,b)=>Math.max(...a.slice(0,2).flatMap((hand,i)=>hand.map((x,j)=>Math.abs(x-b[i][j]))));
let peak=0;
for(const [name,frames] of Object.entries(cues)){
  assert.equal(jump(poseAt(frames,0),rest),0,name+' starts relaxed');
  assert.equal(jump(poseAt(frames,1),rest),0,name+' settles without rewind');
  assert.ok(jump(poseAt(frames,.5),rest)>40,name+' has a stroke');
  let last=rest;
  for(let i=0;i<=150;i++){
    const row=poseAt(frames,i/150);
    assert.ok(row[0].every(Number.isFinite) && row[1].every(Number.isFinite));
    assert.ok(jump(row,last)<22,`${name} frame ${i} jumps ${jump(row,last)}`);
    peak=Math.max(peak,jump(row,last));last=row;
  }
  for(const other of Object.values(cues)){
    const end=poseAt(frames,1,null,other),start=poseAt(other,0,frames);
    assert.ok(jump(end,start)<.001,name+' discontinuous at word boundary');
    assert.deepEqual(end[2],start[2]);
  }
}
console.log('Motion:',Object.keys(cues).length,'cues; all boundaries continuous; peak step',peak.toFixed(2));
// Exercise the real renderer and compare the paths used for a neutral pose.
// A matching endpoint means the on-screen hands actually return to rest.
globalThis.Path2D=class {constructor(d){this.d=d}};
const strokes=[];
const context=new Proxy({stroke(p){if(p?.d)strokes.push(p.d)}},{get:(target,k)=>target[k]||(()=>{})});
const draw=avatar.portrait({getContext:()=>context});
function sample(frames,t,options){
  strokes.length=0;draw(frames,t,null,false,options);
  assert.ok(strokes.every(s=>!/(NaN|undefined|Infinity)/.test(s)));
  return [...strokes];
}
assert.deepEqual(sample(cues.HELP,1),sample(cues.WAIT,0),'draw a shared rest pose');
assert.notDeepEqual(sample(cues.HELP,.4),sample(cues.HELP,.6));
assert.notDeepEqual(sample(cues.WAIT,.5),sample(cues.WAIT,.5,{zoom:true}));
// Enlarging hands should retain a chest backdrop instead of detached sleeves.
const enlarged=sample(cues.HELP,.5,{zoom:true});
assert.ok(enlarged.some(s=>s.startsWith('M210 222V390')),'torso seam in close-up');

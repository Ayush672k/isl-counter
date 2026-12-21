import { strict as assert } from 'node:assert';
import { readFileSync } from 'node:fs';
import {cue, quick} from '../app/conversation/phrases.mjs';
assert.deepEqual(cue('Do you need HELP?'),['HELP']);
assert.deepEqual(cue('do you need any help today?'),['HELP','TODAY']);
assert.deepEqual(cue('Please show your student ID.'),['PLEASE','@card']);
assert.deepEqual(cue('please come back tomorrow'),['PLEASE','TOMORROW']);
assert.deepEqual(cue('No, thank you.'),['NO','THANK_YOU']);
assert.deepEqual(cue('what is your name?'),[]);
assert.deepEqual(cue('yahan rukiye'),['WAIT']);
assert.deepEqual(cue('noteworthy'),[]);
assert.deepEqual(cue('can you show your documents?'),['@paper']);
assert.deepEqual(cue('please help teacher'),['PLEASE','HELP','TEACHER']);
assert.equal(quick('Thumb_Up',.9),'Yes');
assert.equal(quick('None',.9),null);
assert.equal(quick('Thumb_Down',.2),null);
import {hold} from '../app/conversation/camera.mjs';
const read=hold();
for(let t=0;t<500;t+=100)assert.equal(read('Yes',t),null);
assert.equal(read(null,520),null);
assert.equal(read('Yes',750),null);
assert.equal(read('No',800),null);
for(let t=900;t<1600;t+=100)assert.equal(read('No',t),null);
assert.equal(read('No',1600),'No');
assert.equal(read('No',3100),null);

// One missing detection should pause progress, not lose a valid hold.
const steady = hold();
for (const t of [0,120,240,360,480]) assert.equal(steady('Wait',t),null);
assert.equal(steady(null,540),null);
for (const t of [620,730,850]) assert.equal(steady('Wait',t),null);
assert.equal(steady('Wait',965),'Wait');

const changes=[];
const check=hold((label,p)=>changes.push([label,p]));
for (let t=0;t<=600;t+=100) check('Yes',t);
assert.deepEqual(changes.at(-1),['Yes',.75]);
assert.equal(check(null,650,true),null); // second hand breaks the hold
assert.deepEqual(changes.at(-1),[null,0]);
assert.equal(check('Yes',700),null);
assert.equal(check('Yes',800),null);
check('No',880);
assert.deepEqual(changes.at(-1),['No',0]);
check(null,920);check(null,990);
assert.deepEqual(changes.at(-1),[null,0]);
for(const t of [1100,1500,1900,1900])assert.equal(check('No',t),null);
assert.deepEqual(changes.at(-1),['No',0]);
import * as avatar from '../app/conversation/avatar.mjs';
const cues2=JSON.parse(readFileSync(new URL('../build/conversation/motion.json',import.meta.url)));
globalThis.Path2D=class {constructor(d){this.d=d}};
function handsFrame(word,t){
  let m=[1,0,0,1,0,0];
  const stack=[],palms=[];
  const apply=(x,y)=>[m[0]*x+m[2]*y+m[4], m[1]*x+m[3]*y+m[5]];
  const context={
    setTransform:(a,b,c,d,e,f)=>{m=[a,b,c,d,e,f];},
    scale:(x,y)=>{m=[m[0]*x,m[1]*x,m[2]*y,m[3]*y,m[4],m[5]];},
    translate:(x,y)=>{m=[m[0],m[1],m[2],m[3],m[4]+m[0]*x+m[2]*y,m[5]+m[1]*x+m[3]*y];},
    save:()=>stack.push(m.slice()),
    restore:()=>{m=stack.pop();},
    stroke(p){
      if(!p?.d?.endsWith('Z'))return;
      const nums=p.d.match(/-?\d+(?:\.\d+)?/g).map(Number);
      const pts=[];
      for(let i=0;i<nums.length;i+=2)pts.push(apply(nums[i],nums[i+1]));
      palms.push(pts);
    },
  };
  const canvas={getContext:()=>new Proxy(context,{get:(target,k)=>target[k]??(()=>{})})};
  avatar.portrait(canvas);
  const draw=avatar.hands(canvas);
  draw(cues2[word],t);
  return palms;
}
for(const word of ['HELP','PLEASE','TEACHER']){
  for(const t of [0.2,0.5,0.8]){
    const palms=handsFrame(word,t);
    assert.equal(palms.length,4,`${word} draws two hands`);
    for(const pts of palms){
      for(const [x,y] of pts){
        assert.ok(x>24&&x<936&&y>24&&y<736,`${word} @${t} stays in frame (${x},${y})`);
      }
    }
  }
}
console.log('Hands renderer check passed');

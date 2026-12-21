import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {sample,library} from '../app/conversation/rig.mjs';
import {framing} from '../app/conversation/stage.mjs';
import {names} from '../app/conversation/phrases.mjs';
function bytes(name){
 const b=readFileSync('build/conversation/'+name);
 assert.ok(gunzipSync(readFileSync('build/conversation/'+name+'.gz')).equals(b));
 return b.buffer.slice(b.byteOffset,b.byteOffset+b.length);
}
const m=bytes('guide-v2.mesh'),[nv,ni]=new Uint32Array(m,0,2);
assert.equal(m.byteLength,8+nv*120+ni*2);assert.equal(ni%3,0);
const verts=new Float32Array(m,8,nv*30);assert.ok(verts.every(Number.isFinite));
for(let i=0;i<nv*30;i+=30){
 assert.ok(verts.subarray(i+13,i+17).every(k=>Number.isInteger(k)&&k>=0&&k<80));
 const weights=verts.subarray(i+17,i+21);assert.ok(weights.every(w=>w>=0&&w<=1));
 assert.ok(Math.abs(weights.reduce((a,b)=>a+b,0)-1)<1e-5);
}
assert.ok(new Uint16Array(m,8+120*nv,ni).every(i=>i<nv));
const data=bytes('signs-v2.rig'),rig=library(data);assert.throws(()=>library(data.slice(0,-1)));
assert.deepEqual([...rig.keys()].sort(),Object.keys(names).filter(k=>k[0]!=='@').sort());
const dot=(a,b,i)=>a[i]*b[i]+a[i+1]*b[i+1]+a[i+2]*b[i+2]+a[i+3]*b[i+3];
let endpoints,lowest=1,total=0;
for(const [key,track] of rig){
 let prev;
 for(let j=0;j<=48;j+=.5){
  const v=sample(track,j/48,new Float32Array(640));assert.ok(v.every(Number.isFinite));total++;
  const [x,y,w]=framing(key,j,true);assert.ok(x>=0&&y>=0&&w>0&&x+w<=1.000001&&y+w<=1.000001,key);
  for(let i=0;i<640;i+=8){
   const norm=Math.sqrt(dot(v,v,i));assert.ok(norm>.85&&norm<1.000001,key+' '+j+' '+norm);
   if(Number.isInteger(j))assert.ok(Math.abs(norm-1)<1e-5);
   if(prev){const cos=dot(v,prev,i)/norm/Math.sqrt(dot(prev,prev,i));assert.ok(cos>Math.cos(Math.PI/16),key+' step change at '+j);lowest=Math.min(cos,lowest)}
   if(j===0||j===48){endpoints??=v;const sign=Math.sign(dot(endpoints,v,i));for(let u=i;u<i+8;u++)assert.ok(Math.abs(endpoints[u]-sign*v[u])<1e-5,'neutral mismatch: '+key)}
  }
  prev=v;
 }
}
const html=readFileSync('app/conversation/index.html','utf8');
assert.doesNotMatch(html,/id="seek"|id="part"|type="range"/);
assert.doesNotMatch(html.split('<div class="art">')[1].split('</div>')[0],/<video|<span|<input/);
console.log({vertices:nv,triangles:ni/3,signs:rig.size,poses:total,minAdjacentCos:lowest,neutral:'identical'});

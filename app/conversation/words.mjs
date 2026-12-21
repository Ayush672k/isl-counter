// Same temporal descriptor at build time and in the browser. No images or live
// landmarks cross the network. Input: unmirrored normalized camera coordinates.
const diff = (a,b) => a.map((x,i)=>x-b[i]);
const norm = v => Math.hypot(...v);
const unit = v => { const n=norm(v)||1; return v.map(x=>x/n); };
const dot = (a,b) => a.reduce((s,x,i)=>s+x*b[i],0);
const mean = rows => rows[0].map((_,i)=>rows.reduce((s,r)=>s+r[i],0)/rows.length);
const valid = h => h?.length===21 && h.every(p=>p.length===3 && p.every(Number.isFinite)) && norm(diff(h[0],h[9]))>.004;

function encode(sequence) {
  const frames=sequence.map(hands=>hands.filter(valid).sort((a,b)=>a[0][0]-b[0][0])).filter(h=>h.length);
  if(frames.length<8 || frames.length<sequence.length*.2) return null;
  const xs=frames.map(h=>h[0]);
  const size=xs.map(h=>norm(diff(h[9],h[0]))).sort((a,b)=>a-b)[Math.floor(xs.length/2)];
  const centre=mean(xs.map(h=>h[0]));
  const features=xs.map((h,i)=>{
    const pose=unit(h.slice(1).flatMap(p=>diff(p,h[0])));
    const bones=unit(h.slice(1).flatMap((p,k)=>unit(diff(p,h[k%4===0?0:k]))));
    const wrist=diff(h[0],centre).slice(0,2).map(v=>.13*Math.max(-2,Math.min(2,v/size)));
    return [...pose,...bones,...wrist,frames[i].length===2?.65:0];
  });
  const blocks=Array.from({length:5},(_,k)=>mean(features.slice(Math.floor(k*features.length/5),Math.floor((k+1)*features.length/5))));
  return unit(blocks.flat());
}

export function fit(examples){
  const groups=new Map();
  for(const [label,frames] of examples){
    const x=encode(frames);
    if(!x || !label) continue;
    if(!groups.has(label)) groups.set(label,[]);
    groups.get(label).push(x);
  }
  return Object.fromEntries([...groups].map(([label,rows])=>[label,unit(mean(rows)).map(v=>+v.toFixed(6))]));
}

export function rank(sequence,model){
  const vector=encode(sequence);
  if(!vector) return [];
  return Object.entries(model).map(([word,c])=>[word,dot(vector,c)]).sort((a,b)=>b[1]-a[1]);
}
// Require sustained displacement, not just a hand shape, tracking noise or
// one outlying frame. Scale by palm size so distance from the camera can vary.
function hasMotion(sequence){
  const hands=sequence.map(f=>f.filter(valid).sort((a,b)=>a[0][0]-b[0][0])[0]).filter(Boolean);
  if(hands.length<8)return false;
  const median=xs=>xs.sort((a,b)=>a-b)[Math.floor(xs.length/2)];
  const minimum=.14*median(hands.map(h=>norm(diff(h[0],h[9]))));
  const centres=[0,4,8,12,16,20].map(i=>[i,median(hands.map(h=>h[i][0])),median(hands.map(h=>h[i][1]))]);
  const moved=hands.filter(h=>centres.filter(([i,x,y])=>Math.hypot(h[i][0]-x,h[i][1]-y)>minimum).length>=3);
  return moved.length>=Math.max(2,hands.length*.18);
}
export function guess(sequence,model,leftHanded=false){
  // Only reflect when the signer requests it. Choosing the best of two
  // orientations can turn a weak Wait suggestion into a confident Thank you.
  if(leftHanded)sequence=sequence.map(f=>f.filter(valid).map(h=>h.map(([x,y,z])=>[1-x,y,z])));
  if(!hasMotion(sequence))return null;
  const best=rank(sequence,model);
  if(best.length<2) return null;
  const [[word,s], [,second]]=best;
  return s>=.85 && s-second>=.05 ? word : null;
}

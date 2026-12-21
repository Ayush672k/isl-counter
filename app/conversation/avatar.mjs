// Neutral hands and arm positions are illustrated. The stroke itself uses
// recorded hand points. Slots are the signer's left (screen right), then right.
const resting=[-1,1].map(d=>[0,0, 10,-7,20,-13,32,-16,41,-13,
  33,-7,49,-8,61,-5,69,0, 35,0,52,1,63,5,70,10,
  33,7,48,10,58,15,64,20, 28,13,40,17,48,22,52,27]
  .map((v,i)=>i%2?344+v:210+d*(v-78)));
const fingers=[17,13,9,5,1];
const ease=t=>t*t*(3-2*t);
function pose(row){return [row?.[0]||resting[0],row?.[1]||resting[1],
  [row?.[2]?.[0]||fingers,row?.[2]?.[1]||fingers]]}
// Rotate about the wrist during entry/exit instead of shrinking a turning palm
// to a dot. The bridge is shared across adjacent words, including their layers.
function bridge(before,after,p){
  const a=pose(before),b=pose(after),t=ease(p);
  if(t<=0)return a;
  if(t>=1)return b;
  const angle=h=>Math.atan2(h[19]-h[1],h[18]-h[0]);
  const hands=[0,1].map(slot=>{
    const h=a[slot],k=b[slot];if(h===k)return h;
    const delta=angle(k)-angle(h),turn=Math.atan2(Math.sin(delta),Math.cos(delta));
    const out=[];
    for(const [hand,rotation,weight] of [[h,turn*t,1-t],[k,turn*(t-1),t]]){
      const c=Math.cos(rotation),s=Math.sin(rotation);
      for(let i=0;i<42;i+=2){
        const x=hand[i]-hand[0],y=hand[i+1]-hand[1];
        out[i]=(out[i]??0)+weight*(hand[0]+x*c-y*s);
        out[i+1]=(out[i+1]??0)+weight*(hand[1]+x*s+y*c);
      }
    }
    return out;
  });
  return [...hands,t<.5?a[2]:b[2]];
}
// Slope-limited cubic interpolation: stay inside the recorded segment even
// when the wrist reverses direction or the fingers meet.
function curve(a,b,c,d,t){
  const tangent=(l,r)=>l*r>0?2*l*r/(l+r):0;
  return b+(c-b)*ease(t)+t*(1-t)*((1-t)*tangent(b-a,c-b)-t*tangent(c-b,d-c));
}
export function poseAt(frames,t,previous=null,next=null){
  if(!frames?.length)return pose();
  const lead=.16, tail=1-lead;
  if(t<lead)return bridge(previous?.at(-1),frames[0],previous?.length ? .5+.5*t/lead : t/lead);
  if(t>tail)return bridge(frames.at(-1),next?.[0],(next?.length ? .5 : 1)*((1-(1-t)/lead)));
  const u=(t-lead)/(tail-lead)*(frames.length-1),i=Math.floor(u),f=u-i;
  const [a,b,c,d]=[-1,0,1,2].map(j=>pose(frames[Math.min(frames.length-1,Math.max(0,i+j))]));
  const hands=[0,1].map(k=>b[k].map((v,j)=>curve(a[k][j],v,c[k][j],d[k][j],f)));
  return [...hands,f<.5?b[2]:c[2]];
}

// Original flat illustration. Only the 21 points of each hand are motion data.
const paper='#fff9ed',hair='#202f38',shine='#3d4650',skin='#e89a6c',light='#ffb682',edge='#9b5139',shadow='#cc7453',jade='#087465',deep='#09584f',gold='#ffba43';
function createPortrait(canvas, defaultHands=false){
  const c=canvas.getContext('2d');
  // Replace, don't stack. Switching Character/Hands reuses this context.
  c.setTransform(2,0,0,2,60,0);c.lineJoin='round';c.lineCap='round';
  function path(s,fill,stroke,w=2){const p=new Path2D(s);if(fill){c.fillStyle=fill;c.fill(p)}if(stroke){c.strokeStyle=stroke;c.lineWidth=w;c.stroke(p)}}
  function oval(x,y,a,b,color,tilt=0){c.beginPath();c.ellipse(x,y,a,b,tilt,0,Math.PI*2);c.fillStyle=color;c.fill()}
  function box(x,y,w,h,r,color){c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=color;c.fill()}
  function sparkle(x,y,size,color){c.save();c.translate(x,y);c.scale(size,size);path('M0 -15 Q1 -1 12 0 Q1 1 0 15 Q-1 1 -12 0 Q-1 -1 0 -15',color);c.restore()}
  function scenery(){
    oval(334,82,34,34,'#ffce69');sparkle(82,107,1.3,'#fffdfa');sparkle(102,84,.62,'#fffdfa');sparkle(356,160,.85,'#fffdfa');
    path('M-18 391Q34 334 4 271Q70 279 71 346Q65 259 95 238Q126 313 94 383Z','#81ceba');
    path('M385 400Q320 335 344 274Q378 298 377 338Q379 261 429 251Q442 287 405 330Q431 307 465 319L444 399Z','#71c6ac');
    path('M370 391Q394 327 416 283M64 383Q56 333 27 298M70 384Q91 339 89 274',null,'#4cad95',3);
    path('M80 175l-17 -7m25 -8 -9 -13m265 64 16 -6m-24 -9 10 -13',null,'#ef9851',5);
  }
  function head(blink){
    oval(230,44,44,37,hair,-.3);path('M207 34q19-26 47-10M242 31q13-9 19 7',null,shine,5);
    path('M202 51q35-13 54 10l-4 14-49-7z',gold);
    path('M144 164Q114 82 162 56Q200 24 251 57Q296 79 276 151Q266 188 233 184L173 188Z',hair);
    for(const x of [144,276]){oval(x,136,13,18,skin);oval(x,137,7,10,shadow);oval(x,153,5,6,gold);oval(x-1,151,2.5,2.5,paper)}
    path('M151 114Q154 60 213 62Q271 64 270 122L267 146Q263 184 211 193Q162 187 154 152Z',skin);
    path('M150 133Q123 73 175 56Q211 38 249 62Q288 83 270 136L261 108Q233 105 205 74Q196 97 160 110Z',hair);
    path('M149 93Q159 61 190 61M221 63Q237 85 258 90',null,shine,5);
    path('M165 116Q177 107 189 113M230 113Q244 107 254 116',null,hair,4.8);
    for(const x of [180,240]){
      oval(x+(x<210?-9:9),148,10,4.6,'#e58563');
      if(blink)path(`M${x-7} 133q7 6 14 0`,null,hair,3);
      else {oval(x,132,6.4,8,hair);oval(x+2,129,2.3,2.5,'white')}
    }
    path('M210 132l-4 11q1 3 7 2',null,edge,2.4);
    path('M193 156Q211 162 228 155Q223 174 210 173Q198 172 193 156Z','#823c36');
    path('M196 157Q210 161 225 156L223 161Q210 165 198 161Z',paper);
    path('M203 170Q211 163 218 169Q212 175 203 170','#f68c7c');
  }
  function body(){
    path('M79 392Q92 239 129 216Q147 206 190 197H230Q291 204 310 239L344 392Z',jade);
    path('M116 399Q119 298 150 256L144 395M303 392Q301 290 272 260L278 393',deep);
    path('M182 159L181 204Q209 236 239 204L237 159Z',skin);
    path('M182 174L238 171L238 195Q205 210 182 188Z',shadow);
    path('M179 196Q192 216 210 218L185 244Q165 232 159 202ZM240 196Q231 212 210 218L232 244Q252 230 258 202Z',paper);
    path('M210 222V390',null,'#369987',2);for(const y of [248,292,336])oval(211,y,3.5,3.5,'#a9e1cb');
    path('M259 264h21v15l-11 6-10-6z','#0c6154');path('M264 270h11',null,'#65b99e',2);
  }
  function arm(h,side){
    const [x,y]=h,shoulder=210+side*69;
    const ex=210+side*122+(x-210)*.16,ey=344+32*Math.tanh((y-255)/65);
    const sleeve=`M${shoulder} 242Q${210+side*123} 268 ${ex} ${ey}`;
    path(sleeve,null,deep,62);path(sleeve,null,jade,56);
    // The cuff and tapered forearm follow a continuous elbow-to-wrist vector.
    const len=Math.hypot(x-ex,y-ey),theta=Math.atan2(y-ey,x-ex);
    c.save();c.translate(ex,ey);c.rotate(theta);
    const cuff=len*.34;
    path(`M0 0H${cuff}`,null,deep,51);path(`M0 0H${cuff}`,null,'#118673',46);
    path(`M${cuff} -17 Q${len*.8} -15 ${len} -11 A11 11 0 0 1 ${len} 11 Q${len*.75} 13 ${cuff} 17Z`,skin,edge,2.6);
    path(`M${cuff+5} 13 L${len-6} 9`,null,'#d57f57',3.5);
    box(cuff-12,-25,18,50,7,deep);box(cuff-11,-24,15,48,6,'#57c6a9');
    c.restore();
  }
  function hand(h,order){
    const point=i=>`${h[i*2]} ${h[i*2+1]}`;
    const mid=(i,j)=>`${(h[i*2]+h[j*2])/2} ${(h[i*2+1]+h[j*2+1])/2}`;
    const outline=[0,1,2,5,9,13,17,0];
    const palm=outline.map((i,k)=>(k?'L':'M')+point(i)).join(' ')+'Z';
    const span=Math.hypot(h[10]-h[34],h[11]-h[35]);
    const width=Math.min(11,Math.max(8,span*.29));
    path(palm,skin,edge,17);path(palm,skin,skin,12);
    oval(h[0],h[1],10,10,skin);
    for(const base of order){
      const i=base,w=width*(i===1?1.22:i===17 ? .83 : 1);
      const reach=Math.hypot(h[i*2+6]-h[i*2],h[i*2+7]-h[i*2+1]);
      // When the tip folds behind the knuckle, project a rounded knuckle
      // instead of drawing a tight loop with a second fingertip on top.
      const fold=i===1?0:ease(Math.max(0,Math.min(1,(w*1.7-reach)/w)));
      const tip=[0,1].map(j=>(1-fold)*h[i*2+6+j]+fold*h[i*2+2+j]);
      const s=`M${point(i)} Q${point(i+1)} ${mid(i+1,i+2)} Q${point(i+2)} ${tip.join(' ')}`;
      path(s,null,'#80432e',w+2.6);path(s,null,light,w);
      oval(h[i*2],h[i*2+1],w*.63,w*.63,skin);
      if(fold<1)oval(...tip,w*.32*(1-fold),w*.32*(1-fold),'#ffcf9e');
    }
  }
  function icon(key,t){
    const id=key==='@card';c.save();c.translate(208,286-10*Math.sin(t*Math.PI));c.rotate(.09*Math.cos(t*Math.PI*2));
    box(-81,-54,162,112,13,deep);box(-81,-60,162,112,13,paper);box(-81,-60,162,24,12,gold);box(-81,-47,162,11,0,gold);
    if(id){box(-65,-22,52,57,8,'#a4e1d3');oval(-39,-4,11,11,jade);oval(-39,22,18,11,jade)}
    for(let i=0;i<3;i++)box(id?0:-62,-18+i*20,(id?62:122)-(i===2?22:0),7,4,i?'#92bab2':deep);
    sparkle(97,-54,1,paper);c.restore();
  }
  return function render(frames,t=.5,illustration=null,blink=false,options={}){
    const handsOnly = defaultHands || !!(options && (options.hands || options.handsView || options.view==='hands' || options.mode==='hands'));
    c.clearRect(-30,0,480,380);c.save();
    if(handsOnly){
      // The recorded points sit on the guide's lap. Fit both hands in the
      // panel instead of leaving them clipped on the bottom edge.
      box(-30,0,480,380,0,'#f3faf6');
      const pose=poseAt(frames,t,options?.previous,options?.next);
      const pts=[];
      for(const slot of [0,1]){
        const h=pose[slot];
        for(let i=0;i<h.length;i+=2)pts.push(h[i],h[i+1]);
      }
      let minX=Infinity,minY=Infinity,maxX=-Infinity,maxY=-Infinity;
      for(let i=0;i<pts.length;i+=2){
        minX=Math.min(minX,pts[i]);maxX=Math.max(maxX,pts[i]);
        minY=Math.min(minY,pts[i+1]);maxY=Math.max(maxY,pts[i+1]);
      }
      const cx=(minX+maxX)/2,cy=(minY+maxY)/2;
      const bw=Math.max(48,maxX-minX),bh=Math.max(48,maxY-minY);
      const s=Math.min((options?.zoom?360:300)/bw,(options?.zoom?280:240)/bh);
      oval(210,308,Math.min(150,bw*s*.46),13,'rgba(20,57,51,.16)');
      c.translate(210,176);c.scale(s,s);c.translate(-cx,-cy);
      for(const slot of [0,1]) hand(pose[slot],pose[2][slot]);
      c.restore();
      return;
    }
    const hands=poseAt(frames,t,options.previous,options.next);
    if(options.zoom){
      box(-30,0,480,380,0,'#103f3d');
      c.translate(210,190);c.scale(1.5,1.5);c.translate(-210,-259);
      // Stay on the guide's shirt, with no partial face or floating arms.
      path('M82 390Q91 225 132 159L169 124H251L288 159Q329 225 338 390Z',jade);
      path('M177 125Q190 157 210 161Q230 157 243 125',null,deep,10);
      path('M210 222V390',null,'#369987',2);
      for(const y of [248,292,336])oval(211,y,3.5,3.5,'#a9e1cb');
    }else{
      scenery();body();
      c.save();c.translate(210,190);c.rotate(.016*Math.sin(2*Math.PI*t));
      c.translate(-210,-190);head(blink);c.restore();
    }
    arm(hands[0],1);arm(hands[1],-1);
    for(const slot of [0,1]) hand(hands[slot],hands[2][slot]);
    if(illustration)icon(illustration,t);
    c.restore();
  };
}

export function portrait(canvas, defaults={}) {
  return createPortrait(canvas, !!(defaults && (defaults.hands || defaults.handsView || defaults.view === "hands" || defaults.mode === "hands")));
}
export function hands(canvas, defaults={}) { return createPortrait(canvas, true); }
export const handView = hands;
export const drawHands = hands;
export const renderHands = hands;

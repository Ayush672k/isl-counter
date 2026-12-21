// Original flat illustration. Only the 21 points of each hand are motion data.
const paper='#fff9ed',hair='#202f38',shine='#3d4650',skin='#e89a6c',light='#ffb682',edge='#9b5139',shadow='#cc7453',jade='#087465',deep='#09584f',gold='#ffba43';
export function portrait(canvas){
  const c=canvas.getContext('2d');
  c.scale(2,2);c.translate(30,0);c.lineJoin='round';c.lineCap='round';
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
  function arm(h,left){
    const side=left?-1:1,x=h?h[0]:210+side*75,y=h?h[1]:417;
    const ex=210+side*105+Math.max(-28,Math.min(28,(x-210)*.18)),ey=Math.min(361,y+90);
    const shoulder=210+side*69;
    const s=`M${shoulder} 239 Q${210+side*115} 264 ${ex} ${ey}`;
    path(s,null,deep,64);path(s,null,jade,57);
    const a=`M${ex} ${ey} L${x} ${y}`;
    path(a,null,deep,50);path(a,null,'#12917a',44);
    const cx=x*.62+ex*.38,cy=y*.62+ey*.38;
    path(`M${cx} ${cy}L${x} ${y}`,null,edge,31);path(`M${cx} ${cy}L${x} ${y}`,null,skin,27);
    path(`M${cx} ${cy}L${cx*.9+ex*.1} ${cy*.9+ey*.1}`,null,'#50bba0',49);
  }
  function hand(h){
    const pt=i=>`${h[i*2]} ${h[i*2+1]}`;
    const palm=[0,1,2,5,9,13,17,0].map((i,k)=>(k?'L':'M')+pt(i)).join(' ')+'Z';
    path(palm,skin,edge,19);path(palm,skin,skin,15);
    for(const i of [17,13,9,5,1]){
      const s=`M${pt(i)}L${pt(i+1)}L${pt(i+2)}L${pt(i+3)}`;
      const w=i===1?13:i===17?9.5:11;
      path(s,null,edge,w+3.2);path(s,null,light,w);
      oval(h[(i+3)*2],h[(i+3)*2+1],w*.32,w*.32,'#ffc496');
    }
    path(palm,skin);oval(h[0],h[1],12,10,skin);
  }
  function icon(key,t){
    const id=key==='@card';c.save();c.translate(208,286-10*Math.sin(t*Math.PI));c.rotate(.09*Math.cos(t*Math.PI*2));
    box(-81,-54,162,112,13,deep);box(-81,-60,162,112,13,paper);box(-81,-60,162,24,12,gold);box(-81,-47,162,11,0,gold);
    if(id){box(-65,-22,52,57,8,'#a4e1d3');oval(-39,-4,11,11,jade);oval(-39,22,18,11,jade)}
    for(let i=0;i<3;i++)box(id?0:-62,-18+i*20,(id?62:122)-(i===2?22:0),7,4,i?'#92bab2':deep);
    sparkle(97,-54,1,paper);c.restore();
  }
  return function render(frames,t=.5,illustration=null,blink=false){
    c.clearRect(-30,0,480,380);scenery();body();head(blink);
    const u=t*((frames?.length||1)-1),a=frames?.[Math.floor(u)],b=frames?.[Math.ceil(u)];
    const hands=[1,0].map(i=>a?.[i]&&b?.[i]?a[i].map((v,j)=>v+(b[i][j]-v)*(u%1)):a?.[i]||b?.[i]);
    hands.forEach((h,i)=>arm(h,i===0));hands.filter(Boolean).reverse().forEach(hand);
    if(illustration)icon(illustration,t);
  };
}

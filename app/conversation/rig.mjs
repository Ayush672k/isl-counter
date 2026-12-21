// Dual-quaternion skinning, 80 bones. This stage renders a texture-mapped mesh, not frames.
const vertex=`#version 300 es
precision highp float;
layout(location=0) in vec3 rest;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 tangent;
layout(location=3) in vec2 uv;
layout(location=4) in vec2 attr;
layout(location=5) in vec4 joints;
layout(location=6) in vec4 weights;
layout(location=7) in vec3 smile;
layout(location=8) in vec3 blink;
layout(location=9) in vec3 brow;
uniform vec4 bones[160];
uniform vec3 cameraBox;
uniform vec4 expression;
uniform vec2 yaw;
out vec3 n,t,b;out vec2 tex;flat out int material;out vec3 pos;
vec3 rotateBy(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
void main(){
 vec4 real=vec4(0.),dual=vec4(0.);vec4 refq=bones[int(joints.x)*2];
 for(int i=0;i<4;i++){
  int offset=int(joints[i])*2;vec4 q=bones[offset];
  float gain=weights[i]*(dot(q,refq)<0.?-1.:1.);
  real+=gain*q;dual+=gain*bones[offset+1];
 }
 float inv=inversesqrt(max(1.e-7,dot(real,real)));real*=inv;dual*=inv;
 vec3 base=rest+smile*expression.x+blink*expression.y+brow*expression.z;
 vec3 p=rotateBy(real,base)+2.*(real.w*dual.xyz-dual.w*real.xyz+cross(real.xyz,dual.xyz));
 p.y+=expression.w*smoothstep(1.,1.5,p.y);
 n=rotateBy(real,normal);t=rotateBy(real,tangent);b=cross(n,t)*attr.x;tex=uv;material=int(attr.y+.5);pos=p;
 p-=vec3(0.,1.02,.04);p.xz=mat2(yaw.x,-yaw.y,yaw.y,yaw.x)*p.xz;p.z+=.05;
 float w=1.-p.z*.30;vec2 off=vec2(1.-cameraBox.z, cameraBox.z-1.)+vec2(-2.,2.)*cameraBox.xy;
 gl_Position=vec4((p.xy/.92+off*w)/cameraBox.z,-p.z,w);
}`;
const fragment=`#version 300 es
precision highp float;precision highp int;
  in vec3 n,t,b;in vec3 pos;in vec2 tex;flat in int material;out vec4 color;
  uniform sampler2D body,head,hair,headN,bodyN;
  uniform vec3 palmA,palmB;
  float shade(vec3 c){vec3 v=c-pos;vec2 o=v.xy-vec2(-.32,.42)*v.z;return smoothstep(.01,.11,v.z)*exp(-dot(o,o)*118.);}
  
  void main(){
   vec4 pix=material==2?texture(hair,tex):material==1?texture(head,tex):texture(body,tex);
   if(pix.a<.42)discard;
   vec3 m=material==2?vec3(0,0,1):2.*(material==1?texture(headN,tex):texture(bodyN,tex)).xyz-1.;
   vec3 normal=normalize(n+t*m.x*.68-b*m.y*.68);
   vec3 key=normalize(vec3(-.50,.73,.85));vec3 edge=normalize(vec3(.95,.45,-.70));
   float diff=max(0.,(dot(normal,key)+.35)/1.35);
   float spec=pow(max(0.,dot(normal,normalize(key+vec3(0,0,1)))),42.);
   float rim=pow(max(0.,dot(normal,edge)),2.);float side=pow(1.-abs(normal.z),3.);
   vec3 c=pix.rgb; c*=vec3(.86,.84,.80)+vec3(.42,.40,.36)*diff;
   c+=vec3(.045,.038,.030)*spec+vec3(.06,.14,.15)*rim+vec3(.02,.04,.045)*side;
   c*=1.-.22*min(1.,shade(palmA)+shade(palmB));
   if(material==1){float eye=length(vec2(abs(pos.x)-.030,pos.y-1.612));c+=.12*exp(-eye*eye*22200.)*spec;}
   c=clamp((c-.08)*1.06+.08,0.,1.);
   color=vec4(c,1.);}
`;
const maps=['body_color','head_color','opacity_color','head_normal','body_normal'];
export function library(bytes){
 const table=new Map(),stride=49*80*8*4+16;
 if(bytes.byteLength!==stride*12)throw Error('Unexpected motion library');
 for(let p=0;p<bytes.byteLength;p+=stride){
  const name=new TextDecoder().decode(new Uint8Array(bytes,p,16)).trim();
  if(!/^[A-Z_]+$/.test(name)||table.has(name))throw Error('Invalid sign key');
  table.set(name,new Float32Array(bytes,p+16,49*640));
 }
 return table;
}
async function data(path){const r=await fetch('/talk/'+path+'?v=3');if(!r.ok)throw Error(path);return r.arrayBuffer()}
async function texture(name){const im=new Image();im.src='/talk/studio-'+name+'.webp?v=3';await im.decode();return im}
export function sample(samples,t,out){
 const z=Math.min(48,Math.max(0,t*48)),a=Math.min(47,Math.floor(z)),w=z-a,j=a*640;
 for(let i=0;i<640;i++)out[i]=samples[j+i]*(1-w)+samples[j+640+i]*w;
 return out;
}
function palm(q,index,x){
 const i=index*8,a=q[i],b=q[i+1],c=q[i+2],d=q[i+3],s=q[i+4],t=q[i+5],u=q[i+6],v=q[i+7];
 const y=1.024,z=.052,k=2/(a*a+b*b+c*c+d*d),l=b*z-c*y,m=c*x-a*z,n=a*y-b*x;
 return [x+k*(d*l+b*n-c*m+d*s-v*a+b*u-c*t),y+k*(d*m+c*l-a*n+d*t-v*b+c*s-a*u),z+k*(d*n+a*m-b*l+d*u-v*c+a*t-b*s)];
}
export async function init(canvas){
 const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,premultipliedAlpha:false,preserveDrawingBuffer:false});
 if(!gl)throw Error('WebGL 2 not supported');
 const shader=(type,src)=>{const a=gl.createShader(type);gl.shaderSource(a,src);gl.compileShader(a);if(!gl.getShaderParameter(a,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(a));return a};
 const pr=gl.createProgram();gl.attachShader(pr,shader(gl.VERTEX_SHADER,vertex));gl.attachShader(pr,shader(gl.FRAGMENT_SHADER,fragment));gl.linkProgram(pr);
 if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(pr));gl.useProgram(pr);
 const [mesh,rig,images]=await Promise.all([data('guide-v2.mesh'),data('signs-v2.rig').then(library),Promise.all(maps.map(texture))]);
 const [nv,ni]=new Uint32Array(mesh,0,2);if(mesh.byteLength!==8+120*nv+ni*2||ni%3)throw Error('Bad topology');
 const buf=(target,data)=>{const b=gl.createBuffer();gl.bindBuffer(target,b);gl.bufferData(target,data,gl.STATIC_DRAW)};
 buf(gl.ARRAY_BUFFER,new Float32Array(mesh,8,nv*30));buf(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(mesh,8+nv*120,ni));
 let offset=0;[3,3,3,2,2,4,4,3,3,3].forEach((size,i)=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,size,gl.FLOAT,false,120,offset);offset+=4*size});
 const loc=name=>gl.getUniformLocation(pr,name);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
 images.forEach((im,i)=>{const tex=gl.createTexture();gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,tex);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.uniform1i(loc(['body','head','hair','headN','bodyN'][i]),i)});
 const [bones,box,expr,angle,A,B]=['bones[0]','cameraBox','expression','yaw','palmA','palmB'].map(loc);
 gl.enable(gl.DEPTH_TEST);gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);
 const q=new Float32Array(640);
 function draw(track,t,framing,yaw,clock,still){
  sample(track,t,q);const lift=Math.sin(Math.PI*t)**2;
  const blink=still?0:.97*Math.exp(-(((clock%5.3-4.32)/.069)**2));
  gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniform4fv(bones,q);gl.uniform3fv(box,framing);gl.uniform2f(angle,Math.cos(yaw),Math.sin(yaw));
  gl.uniform4f(expr,.50+.15*lift,blink,.19*lift,still?0:.003*Math.sin(clock*2.04));gl.uniform3fv(A,palm(q,56,-.55));gl.uniform3fv(B,palm(q,37,.55));
  gl.drawElements(gl.TRIANGLES,ni,gl.UNSIGNED_SHORT,0);
 }
 return {rig,draw,triangles:ni/3};
}

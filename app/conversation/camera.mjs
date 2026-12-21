import {names,quick,playbackOnly} from './phrases.mjs';
import {guess} from './words.mjs';

// Do not lock on a single frame, a stale image or a low-confidence gesture.
export function hold(show=()=>{}){
  let last=null, elapsed=0, seen=0, previous=null, missed=false;
  return (label,now,ambiguous=false)=>{
    const gap=now-previous;
    // A single dropped detection can pause a hold, but never add time to it.
    if(!label && last && !missed && gap>0 && gap<=210 && !ambiguous){
      missed=true;
      return null;
    }
    const continues=last && label===last && !ambiguous && gap>0 && gap<=(missed?260:420);
    if(!continues){elapsed=0;seen=0;last=ambiguous?null:label}
    else if(!missed)elapsed+=gap;
    missed=false;previous=now;
    if(last)seen++;
    const fraction=Math.min(1,elapsed/800,seen/5);
    show(last,fraction);
    return fraction===1?last:null;
  };
}
let loading;
function detector(){
  loading??=import('./vision_bundle.mjs').then(async ({GestureRecognizer,FilesetResolver})=>{
    const files=await FilesetResolver.forVisionTasks('/talk');
    return GestureRecognizer.createFromOptions(files,{
      baseOptions:{modelAssetPath:'/talk/gesture_recognizer.task',delegate:'CPU'},
      runningMode:'VIDEO',numHands:2,minHandDetectionConfidence:.55,
      minHandPresenceConfidence:.55,minTrackingConfidence:.55,
    });
  }).catch(e=>{loading=null;throw e});
  return loading;
}
const available=Object.entries(names).filter(([k])=>!k.startsWith('@') && !playbackOnly.has(k)).map(([,v])=>v).join(' · ');
// This layer uses the same intrinsic size and mirrored contain fit as the video.
function handGuide(layer,video){
  const ctx=layer.getContext('2d');
  return (hands,locked)=>{
    const w=video.videoWidth,h=video.videoHeight;
    if(!w || !h)return;
    if(layer.width!==w||layer.height!==h){layer.width=w;layer.height=h}
    ctx.clearRect(0,0,w,h);
    ctx.strokeStyle=locked?'#70ffdb':'#fff';ctx.lineCap='round';
    ctx.lineWidth=Math.max(2,w/170);ctx.shadowColor='#062e29';ctx.shadowBlur=4;
    const pad=Math.min(w,h)*.045;
    for(const hand of hands){
      const xs=hand.map(p=>p.x*w),ys=hand.map(p=>p.y*h);
      const x0=Math.max(5,Math.min(...xs)-pad),x1=Math.min(w-5,Math.max(...xs)+pad);
      const y0=Math.max(5,Math.min(...ys)-pad),y1=Math.min(h-5,Math.max(...ys)+pad);
      ctx.beginPath();
      for(const [x,dx] of [[x0,pad],[x1,-pad]])for(const [y,dy] of [[y0,pad],[y1,-pad]]){
        ctx.moveTo(x+dx,y);ctx.quadraticCurveTo(x,y,x,y+dy);
      }
      ctx.stroke();
    }
  };
}
export function setup($,mode,done){
  const video=$('video'), start=$('start'), timer=$('timer'), hint=$('hint');
  const text=t=>{if(hint.textContent!==t)hint.textContent=t};
  let stream, ticket=0, raf, idle, frames=[], read, lastFrame, lastVideo, captureAt, model, task;
  const guide=handGuide($('focusHand'),video),meter=$('holdMeter');
  const feedback=(label,progress)=>{
    meter.value=progress;
    for(const tile of $('gestures').children)tile.classList.toggle('tracking',tile.dataset.label===label);
  };
  const title=t=>{start.querySelector('span').textContent=t};
  const shut=()=>{
    ticket++;clearTimeout(idle);cancelAnimationFrame(raf);
    guide([],false);feedback(null,0);meter.hidden=true;
    stream?.getTracks().forEach(t=>t.stop());stream=null;video.srcObject=null;
    $('feed').classList.remove('active');timer.hidden=true;frames=[];captureAt=0;
    $('leftHanded').disabled=false;
    start.disabled=false;start.hidden=false;title('Turn on camera');
  };
  const reset=t=>{shut();text(t);title('Try again')};
  function choose(m){
    shut();mode=m;
    for(const key of ['fast','sign'])$(key).setAttribute('aria-pressed',key===mode);
    $('gestures').hidden=m!=='fast';$('signHelp').hidden=m!=='sign';
    $('wordList').textContent=available;
    text(m==='fast'?'Hold one gesture for a second. These shortcuts aren’t ISL.':'Word suggestions can be wrong. Check before sending.');
  }
  const suggest=label=>{shut();done(label,mode)};
  function result(r,now){
    if(mode==='fast'){
      const g=r.landmarks.length===1 && r.gestures.length===1?r.gestures[0][0]:null;
      const label=quick(g?.categoryName,g?.score);
      const held=read(label,now,r.landmarks.length>1);
      guide(r.landmarks,label);
      text(label?`Hold still… ${label}`:r.landmarks.length>1?'Show just one hand.':r.landmarks.length?'Try facing your hand toward the camera.':'Show one of the gestures below.');
      if(held)suggest(held);
      return;
    }
    guide(r.landmarks,captureAt && now>=captureAt);
    if(!captureAt){
      text(r.landmarks.length?'Hand in view. Tap Start signing when ready.':'Bring your hand into view to check the framing.');return;
    }
    const elapsed=now-captureAt;
    if(elapsed<0){timer.textContent='Get ready…';return}
    timer.textContent='Sign now · '+Math.max(1,Math.ceil((2300-elapsed)/1000));
    frames.push(r.landmarks.map(h=>h.map(({x,y,z})=>[x,y,z])));
    if(elapsed>=2300){
      const word=guess(frames,model,$('leftHanded').checked);
      if(word)suggest(names[word]);
      else reset('No clear match. Try one word again, switch to quick gestures, or type.');
    }
  }
  function loop(id){
    if(id!==ticket)return;
    const now=performance.now();
    if(video.readyState>=2 && now-lastFrame>55 && video.currentTime!==lastVideo){
      lastVideo=video.currentTime;lastFrame=now;
      try{result(task.recognizeForVideo(video,now),now)}
      catch(e){console.warn('Vision failed:',e.message);loading=null;reset('Could not read the camera. Try a different browser or type instead.')}
    }
    if(ticket===id)raf=requestAnimationFrame(()=>loop(id));
  }
  async function begin(){
    if(stream && mode==='sign'){
      $('leftHanded').disabled=true;
      frames=[];captureAt=performance.now()+1300;start.hidden=true;timer.hidden=false;
      timer.textContent='Get ready…';text('Make one sign, then lower your hands.');return;
    }
    if(!navigator.mediaDevices?.getUserMedia){reset('Open the secure link in a browser with camera access, or type instead.');return}
    const id=++ticket;start.disabled=true;title('Preparing…');text('Loading hand recognition on this device. The first time can take a moment.');
    try{
      const ready=await Promise.all([detector(), mode==='sign'?fetch('/talk/words.json').then(r=>r.json()):null]);
      if(id!==ticket)return;
      [task,model]=ready;
      text('Allow camera access to show your hands.');
      const media=await navigator.mediaDevices.getUserMedia({video:{facingMode:'user',width:{ideal:640},height:{ideal:480}},audio:false});
      if(id!==ticket){media.getTracks().forEach(t=>t.stop());return}
      stream=media;video.srcObject=media;$('feed').classList.add('active');
      media.getVideoTracks()[0].onended=()=>{if(id===ticket)reset('Camera stopped. Try again or type.')};
      await video.play();if(id!==ticket)return;
      start.disabled=false;start.hidden=mode==='fast';title('Start signing');
      text(mode==='fast'?'Hold one gesture.':'Ready? Tap Start signing for a short countdown.');
      meter.hidden=mode!=='fast';read=hold(feedback);lastFrame=0;lastVideo=-1;
      idle=setTimeout(()=>reset('Camera paused for privacy. Try again or type.'),45000);loop(id);
    }catch(e){
      if(id!==ticket)return;
      const denied=['NotAllowedError','SecurityError'].includes(e.name);
      if(!denied)console.warn('Camera setup:',e.message);
      reset(denied?'Camera access is off. Allow it in browser settings, or type instead.':
        e.name==='NotFoundError'?'No camera found. Please type your reply.':'Camera unavailable. Check your connection and camera, or type instead.');
    }
  }
  $('fast').onclick=()=>choose('fast');$('sign').onclick=()=>choose('sign');start.onclick=begin;choose(mode);
  return ()=>{shut();$('fast').onclick=$('sign').onclick=start.onclick=null};
}